# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 Hrishikesh Jadhav
"""The meetings app's scripts parse: one syntax error leaves the whole app blank."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import quickjs

from wirenote import ui

# The installed package's copy, so a run against the wheel checks the scripts that ship.
STATIC = Path(ui.__file__).parent / "static"
SCRIPTS = sorted(STATIC.glob("*.js"))

# Comments and a "use strict" directive, which must stay first to keep strict mode.
PROLOGUE = re.compile(r"""(?:\s+|//[^\n]*|/\*.*?\*/|(["'])use strict\1;?)*""", re.S)
STOP = 'throw "parsed"; '


def parse(source: str) -> None:
    # A script is parsed in full before its first statement runs, so stopping there checks
    # the grammar browsers use (no top-level return) without running code that needs a DOM.
    at = PROLOGUE.match(source).end()
    try:
        quickjs.Context().eval(source[:at] + STOP + source[at:])
    except quickjs.JSException as e:
        if str(e).splitlines()[0] != "parsed":
            raise


def test_the_app_script_ships():
    assert STATIC / "app.js" in SCRIPTS


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_script_parses(script):
    parse(script.read_text(encoding="utf-8"))


@pytest.mark.parametrize("source", [
    'const hint = "Run "ant auth login" in a terminal.";',
    "// a top-level return parses in a function body, not in a script\nreturn;",
    '"use strict";\nwith (Math) { max(1, 2); }',
])
def test_syntax_errors_are_caught(source):
    with pytest.raises(quickjs.JSException, match="SyntaxError"):
        parse(source)


def test_the_prep_page_has_its_own_view_so_a_status_refresh_does_not_replace_it():
    src = (STATIC / "app.js").read_text()
    body = src[src.index("async function renderPrep"):]
    assert 'state.view = "prep";' in body.split("\n}\n")[0]


# Behaviour of single functions, run in QuickJS with the DOM and the server stubbed out ------

def _function(name: str) -> str:
    """The source of one top-level function of app.js."""
    src = (STATIC / "app.js").read_text()
    start = re.search(rf"^(?:async )?function {name}\(", src, re.M).start()
    return src[start:src.index("\n}\n", start) + 2]


def _run(ctx: quickjs.Context, code: str):
    out = ctx.eval(code)
    while ctx.execute_pending_job():
        pass
    return out


DESKTOP_STUBS = """
var els = {}, toasts = [], saves = [], state = {};
function h(tag, attrs) { var el = { tag: tag, attrs: attrs || {} }; if (el.attrs.id) els[el.attrs.id] = el; return el; }
function shortcutsHint() { return ""; }
function toast(text) { toasts.push(text); }
function api(url, opts) { return new Promise(function (ok, fail) { saves.push({ body: opts.body, ok: ok, fail: fail }); }); }
var s = { editable: { global_shortcuts: false, launcher_search: false }, shortcut_keys: null };
desktopCard(s);
"""


@pytest.mark.parametrize("box_id,key,on_text", [("launcher-search", "launcher_search", "Launcher search on."),
                                                ("global-shortcuts", "global_shortcuts", "Shortcuts on.")])
def test_a_desktop_switch_is_held_while_it_saves_and_reports_what_it_sent(box_id, key, on_text):
    ctx = quickjs.Context()
    _run(ctx, _function("desktopCard") + DESKTOP_STUBS)
    _run(ctx, f'var box = els["{box_id}"]; box.checked = true; box.onchange();')
    assert ctx.eval("box.disabled") is True                  # no second save while this one runs
    assert ctx.eval(f"saves[0].body.changes.{key}") is True
    _run(ctx, "box.checked = false;")                        # the box changed under the save
    _run(ctx, f'saves[0].ok({{ editable: {{ {key}: true }} }});')
    assert ctx.eval("toasts[0]").startswith(on_text)         # what was saved, not what the box says now
    assert ctx.eval("box.disabled") is False and ctx.eval("box.checked") is True

    _run(ctx, "box.checked = false; box.onchange();")        # turning it off...
    assert ctx.eval(f"saves[1].body.changes.{key}") is False
    assert ctx.eval("box.disabled") is True
    _run(ctx, "saves[1].fail(new Error('nope'));")           # ...fails: back to on
    assert ctx.eval("box.checked") is True and ctx.eval("toasts[1]") == "nope"
    assert ctx.eval("box.disabled") is False


ROUTE_STUBS = """
var log = [], toasts = [], finish = null, fail = null, location = { hash: "#/?q=anna" };
var state = { query: "", calls: ["all"] }, searchBox = { value: "" };
function $() { return searchBox; }
function toast(text) { toasts.push(text); }
function refreshList() {
  log.push("refresh");
  return new Promise(function (ok) {
    finish = function () { state.calls = ["filtered"]; ok(true); };
    fail = function (message) { state.listError = message; ok(false); };
  });
}
function renderHome() { log.push("home:" + (state.listError ? "error" : state.calls.join())); }
"""


def test_a_launcher_query_link_shows_the_home_page_of_the_filtered_list():
    ctx = quickjs.Context()
    _run(ctx, _function("route") + ROUTE_STUBS + "route();")
    assert ctx.eval("state.query") == "anna" and ctx.eval("searchBox.value") == "anna"
    assert ctx.eval("log.join('|')") == "refresh"            # not the cards of the whole list
    _run(ctx, "finish();")
    assert ctx.eval("log.join('|')") == "refresh|home:filtered"


def test_a_launcher_query_link_left_before_the_list_loads_draws_nothing():
    ctx = quickjs.Context()
    _run(ctx, _function("route") + ROUTE_STUBS + "route();")
    _run(ctx, 'location.hash = "#/settings"; finish();')     # you went on before it answered
    assert ctx.eval("log.join('|')") == "refresh"


def test_a_launcher_query_link_whose_search_fails_says_so_and_draws_no_cards():
    ctx = quickjs.Context()
    _run(ctx, _function("route") + ROUTE_STUBS + "route();")
    _run(ctx, 'fail("HTTP 500");')
    # The home page says it failed, in place of the whole list's cards, which would look like hits
    assert ctx.eval("log.join('|')") == "refresh|home:error"
    assert ctx.eval("state.calls.length") == 0               # the sidebar does not keep them either
    assert ctx.eval("toasts.join('|')") == "Search failed: HTTP 500"

    ctx = quickjs.Context()                                  # gone elsewhere meanwhile: nothing to say
    _run(ctx, _function("route") + ROUTE_STUBS + "route();")
    _run(ctx, 'location.hash = "#/settings"; fail("HTTP 500");')
    assert ctx.eval("toasts.length") == 0


STATUS_STUBS = """
var state = { statusKey: "[null,{}]", view: "home", calls: ["old"], status: {} }, log = [], loads = [];
function api() { return Promise.resolve({ recording_id: "r1", jobs: {} }); }
function renderSidebarStatus() {}
function renderBanner() {}
function openCall() { log.push("call"); }
function renderHome() { log.push("home"); }
function refreshList() { var ok = loads.shift(); if (ok) state.calls = ["new"]; return Promise.resolve(ok); }
"""


def test_a_status_change_whose_list_fails_redraws_nothing_and_tries_again():
    ctx = quickjs.Context()
    _run(ctx, _function("refreshStatus") + STATUS_STUBS)
    _run(ctx, "loads = [false]; refreshStatus();")           # a recording started; the list did not load
    assert ctx.eval("log.length") == 0                       # no home page drawn from the old list
    assert ctx.eval("state.statusKey") == "[null,{}]"        # so the next poll sees the change again
    _run(ctx, "loads = [true]; refreshStatus();")
    assert ctx.eval("log.join('|')") == "home" and ctx.eval("state.calls.join()") == "new"


LIST_STUBS = """
var state = { query: "anna", calls: ["all"] }, drawn = 0, reply = null, result = null;
function renderList() { drawn += 1; }
function api(url) { return new Promise(function (ok, fail) { reply = { ok: ok, fail: fail, url: url }; }); }
"""


def test_refresh_list_says_whether_it_loaded():
    ctx = quickjs.Context()
    _run(ctx, _function("refreshList") + LIST_STUBS)
    _run(ctx, "refreshList().then(function (ok) { result = ok; }); reply.fail(new Error('HTTP 500'));")
    assert ctx.eval("result") is False and ctx.eval("state.listError") == "HTTP 500"
    assert ctx.eval("state.calls.join()") == "all" and ctx.eval("drawn") == 0
    _run(ctx, "refreshList().then(function (ok) { result = ok; }); reply.ok({ calls: ['filtered'] });")
    assert ctx.eval("reply.url") == "/api/calls?q=anna"
    assert ctx.eval("result") is True and ctx.eval("state.calls.join()") == "filtered" and ctx.eval("drawn") == 1
    assert ctx.eval("state.listError") == ""
