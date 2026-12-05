"""English prosody, yoinked from CMUdict via ``pronouncing``.

``pronouncing`` wraps the CMU Pronouncing Dictionary, so syllables and rhyme
parts are lookup rather than guesswork. The tiny heuristic at the bottom is only
a fallback for words the dictionary does not know (names, invented words, typos).

If the library is missing the engine still runs: install with
``pip install pronouncing`` to get dictionary-quality scansion.
"""

from __future__ import annotations

import re

try:  # yoinked: https://github.com/bootphon/pronouncing
    import pronouncing
except Exception:  # pragma: no cover - fallback for a bare stdlib install
    pronouncing = None

_WORD = re.compile(r"[A-Za-z']+")
_VOWELS = re.compile(r"[aeiouy]+")
_TURN_MARKERS = (
    "but", "yet", "still", "though", "although", "until", "unless", "or",
    "only", "not", "no", "do not", "let", "wait", "then", "when",
)
_FILLERS = (
    "very", "really", "truly", "just", "simply", "actually", "basically",
    "literally", "quite", "rather", "somehow", "perhaps", "maybe",
)


def words(text: str) -> list[str]:
    return [w.lower().strip("'") for w in _WORD.findall(text)]


def _heuristic_syllables(word: str) -> int:
    word = word.replace("'", "")
    if not word:
        return 0
    groups = _VOWELS.findall(word)
    count = len(groups) or 1
    if word.endswith("e") and not word.endswith(("le", "ee", "ye", "ie")):
        count -= 1
    if word.endswith("es") and not word.endswith(("ses", "zes", "ches", "shes", "xes")):
        count -= 1
    if word.endswith("ed") and not word.endswith(("ted", "ded")):
        count -= 1
    return max(1, count)


def syllables(text: str) -> int:
    total = 0
    for word in words(text):
        count = None
        if pronouncing is not None:
            phones = pronouncing.phones_for_word(word)
            if phones:
                count = pronouncing.syllable_count(phones[0])
        total += count if count else _heuristic_syllables(word)
    return total


def has_turn(text: str) -> bool:
    lowered = " " + text.lower() + " "
    return any(f" {marker} " in lowered for marker in _TURN_MARKERS)


def fillers(text: str) -> list[str]:
    lowered = " " + text.lower() + " "
    return [word for word in _FILLERS if f" {word} " in lowered]


def alliteration(text: str) -> float:
    """Crude texture score in [0, 1] for repeated stressed onsets."""
    tokens = words(text)
    onsets: dict[str, int] = {}
    for token in tokens:
        if len(token) < 3:
            continue
        onset = token[0]
        if onset in "aeiouy":
            continue
        onsets[onset] = onsets.get(onset, 0) + 1
    if not onsets:
        return 0.0
    repeated = sum(value - 1 for value in onsets.values() if value > 1)
    return min(1.0, repeated / max(1, len(tokens) // 3))


def _suffix_key(terminal: str) -> str:
    terminal = re.sub(r"[^a-z]", "", terminal)
    if not terminal:
        return "?"
    for suffix in (
        "ight", "ound", "ance", "ence", "tion", "sion", "ould", "eep", "eap",
        "ain", "ane", "eam", "een", "ean", "own", "one", "ome", "ove", "ore",
        "are", "air", "ear", "eer", "ire", "urn", "ark", "art", "ast", "ost",
        "old", "olt", "ind", "ing", "ink", "ick", "ack", "ock", "uck", "all",
        "ell", "ill", "oll", "ull", "ass", "ess", "iss", "oss", "uss", "ay",
        "ey", "oy", "uy", "ow", "ew", "aw", "ee", "ea", "oo", "ou", "ie",
    ):
        if terminal.endswith(suffix):
            return suffix.upper()
    return terminal[-2:].upper()


def rhyme_key(text: str) -> str:
    """CMUdict rhyme part when available; suffix fallback otherwise."""
    tokens = words(text)
    if not tokens:
        return "?"
    terminal = tokens[-1]
    if pronouncing is not None:
        phones = pronouncing.phones_for_word(terminal)
        if phones:
            return pronouncing.rhyming_part(phones[0])
    return _suffix_key(terminal)


def rhymes(left_text: str, right_text: str) -> bool:
    left = rhyme_key(left_text)
    right = rhyme_key(right_text)
    return bool(left and right and left != "?" and left == right)


def stress_hint(text: str) -> str:
    """A visual hint: capitalise words with more than one syllable."""
    out = []
    for word in text.split():
        out.append(word.capitalize() if syllables(word) > 2 else word)
    return " ".join(out)
