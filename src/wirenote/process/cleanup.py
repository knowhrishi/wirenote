# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 Hrishikesh Jadhav
"""Drop words a speech engine made up (docs/dev/PLAN.md › Defaults, "Transcript cleanup").

Whisper, through faster-whisper or whisper.cpp, sometimes writes text on silence or
noise: a video outro ("Thanks for watching", "Untertitel der Amara.org-Community"),
"[Music]" or "♪", or one word or a short phrase over and over. This runs on every
engine's words before they become lines. It only drops words and never changes a time,
so the transcript stays in step with the audio.

It is strict so real speech stays: a word
or phrase must come more than 3 times in a row, a short pause apart, before the extra
copies go, and a phrase list only drops a sentence that says nothing else.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .speakers import Word, sentences

# More copies in a row than this, with short pauses between them, are a loop: only the
# first copy stays. "no, no" and "very very" are real speech and stay.
MAX_REPEATS = 3
# Phrases of 2 to 5 words are checked for loops; single words always are.
PHRASE_MIN_WORDS = 2
PHRASE_MAX_WORDS = 5
# A longer pause between two copies means they were said apart (a "Yeah." now and
# another later), not a loop. The same pause ends a sentence (speakers.MAX_PAUSE_S).
REPEAT_MAX_GAP_S = 1.0
# A sentence whose words are more than this share repeats is dropped,
# from this many words on; shorter ones are too short to tell.
REPEAT_RATIO = 0.7
REPEAT_RATIO_MIN_WORDS = 4

# Whole sentences that are video outros and subtitle credits, never meeting speech.
# Matched against the whole sentence, lower case, punctuation ignored. Plain "Thank
# you", "Thanks", "Bye" and "Okay" are said in calls and are not here.
_OUTROS = [
    r"(thanks|thank you)( (so|very) much)?( (all|everyone|guys))? for watching"
    r"( (this|the|my|our) video)?",
    r"((dont forget to|be sure to|please) )+(like and )?subscribe( to (my|our|the|this) channel)?",
    r"(like and )?subscribe to (my|our|the|this) channel",
    r"like and subscribe",
    r"see you in the next video",
    r"(subtitles|subtitled|captions|captioned|transcribed) by( .*)?",
    r"subtitles by the amara org community",
    # German: well-known Whisper inventions from subtitled TV in its training data.
    r"(vielen )?danke? (euch |dir |ihnen )?(fürs|für das|für ihr|für eure) zuschauen",
    r"untertitel(ung)? (der|von der) amara org community",
    r"untertitel(ung)? (im auftrag )?(des|vom) zdf( .*)?",
]
_OUTRO = re.compile(rf"(?:{'|'.join(_OUTROS)})(?: (?:{'|'.join(_OUTROS)}))*")
# Sounds Whisper writes in brackets instead of words: "[Music]", "(applause)", "*Lachen*".
_SOUNDS = re.compile(r"\b(music|musik|applause|applaus|laugh\w*|lachen|gelächter|silence|stille|"
                     r"inaudible|unverständlich|blank audio|noise|static|cough\w*|sigh\w*)\b")
_NOTES = "♪♫♬"


def _norm(text: str) -> str:
    """Lower case, apostrophes gone, other punctuation as spaces: "Don't!" -> "dont"."""
    text = re.sub(r"['’`]", "", text.lower())
    return " ".join(re.sub(r"[^\w]+", " ", text).split())


@dataclass
class Cleaned:
    words: list[Word]
    dropped: int


def _close(words: list[Word], lo: int, hi: int) -> bool:
    """Every word in words[lo:hi] follows the one before it after a short pause."""
    return all(words[k].start - words[k - 1].end <= REPEAT_MAX_GAP_S for k in range(lo + 1, hi))


def _loops(words: list[Word]) -> list[Word]:
    """Keep the first copy of a word or short phrase said more than MAX_REPEATS times in a row."""
    keys = [_norm(w.text) for w in words]
    out: list[Word] = []
    i = 0
    while i < len(words):
        if not keys[i]:
            out.append(words[i])
            i += 1
            continue
        skipped = False
        for n in (1, *range(PHRASE_MIN_WORDS, PHRASE_MAX_WORDS + 1)):
            phrase = keys[i:i + n]
            if len(phrase) < n or not all(phrase) or (n > 1 and len(set(phrase)) == 1):
                continue
            copies = 1
            while keys[i + copies * n:i + (copies + 1) * n] == phrase \
                    and _close(words, i + (copies - 1) * n, i + (copies + 1) * n):
                copies += 1
            if copies > MAX_REPEATS:
                out += words[i:i + n]
                i += copies * n
                skipped = True
                break
        if not skipped:
            out.append(words[i])
            i += 1
    return out


def _sounds_only(words: list[Word]) -> list[Word]:
    """Words left after "[...]" markers, sound words in "(...)" or "*...*", and "♪" parts."""
    text = "".join(w.text for w in words)
    spans = [m.span() for m in re.finditer(r"\[[^\]]*\]", text)]
    spans += [m.span() for m in re.finditer(r"\([^)]*\)|\*[^*]*\*", text) if _SOUNDS.search(m.group().lower())]
    # Lyrics often come with only a leading note: a note part runs to the next one or the end.
    spans += [m.span() for m in re.finditer(rf"[{_NOTES}][^{_NOTES}]*[{_NOTES}]?", text)]
    if not spans:
        return words
    keep, pos = [], 0
    for w in words:
        lo = pos
        pos += len(w.text)
        rest = "".join(c for k, c in enumerate(w.text, lo) if not any(a <= k < b for a, b in spans))
        if rest == w.text or _norm(rest):
            keep.append(w)
    return keep


def _made_up(words: list[Word]) -> bool:
    """A whole sentence that is an outro, a credit, sounds only, or mostly repeats."""
    text = _norm("".join(w.text for w in words))
    if not text or _OUTRO.fullmatch(text):
        return True
    keys = [k for k in (_norm(w.text) for w in words) if k]
    if len(keys) < REPEAT_RATIO_MIN_WORDS:
        return False
    return (len(keys) - len(set(keys))) / len(keys) > REPEAT_RATIO


def clean(words: list[Word]) -> Cleaned:
    """The words without loops and without sentences the engine made up."""
    looped = _loops(words)
    kept: list[Word] = []
    for sent in sentences(looped):
        sent = _sounds_only(sent)
        if sent and not _made_up(sent):
            kept += sent
    return Cleaned(kept, len(words) - len(kept))
