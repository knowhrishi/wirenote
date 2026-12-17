# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 Hrishikesh Jadhav
"""Transcript cleanup: loops and text Whisper makes up on silence go, real speech stays."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from wirenote.config.settings import Settings
from wirenote.process import transcribe
from wirenote.process.cleanup import clean
from wirenote.process.engines import Heard
from wirenote.process.speakers import SpeakerBook, Word

from test_capture import pw_header


def said(text: str, start: float = 0.0, step: float = 0.4) -> list[Word]:
    """Words a short pause apart, as an engine gives them."""
    return [Word(round(start + i * step, 2), round(start + i * step + 0.3, 2), " " + w)
            for i, w in enumerate(text.split())]


def texts(words: list[Word]) -> str:
    return "".join(w.text for w in words).strip()


def test_a_word_said_over_and_over_keeps_one_copy():
    words = said("So the the the the the the plan is fine.")
    out = clean(words)
    assert texts(out.words) == "So the plan is fine."
    assert out.dropped == 5
    # Words are dropped, never moved: what stays keeps its own times.
    assert [(w.start, w.end) for w in out.words] == [
        (w.start, w.end) for w in words if w in out.words]
    assert out.words[1] is words[1]


def test_a_looping_phrase_keeps_one_copy():
    words = said("We can start. " + "Let me check. " * 6 + "Next point.")
    assert texts(clean(words).words) == "We can start. Let me check. Next point."


def test_a_sentence_that_is_mostly_repeats_is_dropped():
    words = said("okay so okay so okay okay so okay so okay.") + said("Real words here.", 10.0)
    assert texts(clean(words).words) == "Real words here."


def test_outros_and_sound_markers_on_silence_are_dropped():
    words = (said("Let's wrap up.") + said("Thanks for watching!", 5.0)
             + said("Please like and subscribe.", 10.0) + said("Subtitles by Example Studio", 15.0)
             + said("[Music]", 20.0) + said("♪ la la la ♪", 25.0) + said("(applause)", 30.0)
             + said("[MUSIC PLAYING] Okay, back to the agenda.", 35.0))
    assert texts(clean(words).words) == "Let's wrap up. Okay, back to the agenda."


def test_german_subtitle_credits_are_dropped():
    words = (said("Das war's für heute.") + said("Untertitel der Amara.org-Community", 5.0)
             + said("Untertitel im Auftrag des ZDF für funk, 2017", 10.0)
             + said("Vielen Dank fürs Zuschauen.", 15.0) + said("Bis morgen.", 20.0))
    assert texts(clean(words).words) == "Das war's für heute. Bis morgen."


def test_real_speech_stays_as_it_was():
    words = (said("Thank you.") + said("No, no, that is very very good.", 3.0)
             + said("Thanks.", 8.0) + said("Bye.", 11.0) + said("Okay.", 14.0)
             + said("Yeah.", 20.0) + said("Yeah.", 30.0) + said("Yeah.", 40.0) + said("Yeah.", 50.0)
             + said("I think it works, I think it works.", 60.0)
             + said("Subscribe to the newsletter?", 65.0))
    out = clean(words)
    assert out.words == words and out.dropped == 0


def test_the_transcript_of_a_call_leaves_out_what_the_engine_made_up(tmp_path, monkeypatch):
    class LoopingEngine:
        name = "whisper"

        def hear(self, audio):
            words = (said("Thank you.", 1.0) + said("No, no, very very good.", 3.0)
                     + said("Thanks for watching.", 6.0) + said("and " * 8, 9.0))
            return Heard(words, "en", 0.9, 4.0)

    monkeypatch.setattr(transcribe, "make_engine", lambda settings, vocabulary: LoopingEngine())
    path = tmp_path / "mic-000.wav"
    audio = np.zeros(16000 * 12, "<i2").tobytes()
    path.write_bytes(pw_header(len(audio)) + audio)
    tr = transcribe.Transcriber(replace(Settings(), diarize=False))
    lines, run = tr.segment(path, 100.0, "mic", SpeakerBook(0.55))
    assert [(l.speaker, l.start, l.end, l.text) for l in lines] == [
        ("Me", 101.0, 101.7, "Thank you."),
        ("Me", 103.0, 104.9, "No, no, very very good."),
        ("Me", 109.0, 109.3, "and")]
    assert run["dropped_words"] == 3 + 7
