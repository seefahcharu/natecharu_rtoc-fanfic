"""Critic v0: the part that refuses to reward fog.

Weights are fixed by the brief:

    emotional resonance   25%
    imagery / originality 20%
    musicality            20%
    philosophical coherence 20%
    economy               15%

The critic does four things a useful editor does:

1. scores the whole poem on those five axes;
2. names the weakest line and says why;
3. demands specific revisions;
4. penalises cliché, syncretism, and abstraction that hides behind incense.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import re

from .model import Poem
from .prosody import alliteration, fillers, has_turn, rhymes, syllables, words
from .seed import Cosmology

WEIGHTS = {
    "emotional_resonance": 0.25,
    "imagery": 0.20,
    "musicality": 0.20,
    "coherence": 0.20,
    "economy": 0.15,
}

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "than", "so", "to", "of",
    "in", "on", "at", "by", "for", "with", "from", "into", "over", "under", "is",
    "are", "was", "were", "be", "been", "being", "am", "do", "does", "did", "has",
    "have", "had", "it", "its", "this", "that", "these", "those", "as", "not",
    "no", "nor", "my", "me", "i", "you", "your", "we", "our", "he", "she", "they",
    "his", "her", "their", "them", "him", "us", "who", "what", "when", "where",
    "why", "how", "which", "there", "here", "all", "any", "some", "one", "two",
    "three", "very", "just", "still", "yet", "only", "own", "same", "more",
}

COLLAPSE_PHRASES = (
    "all paths lead",
    "many names for the same",
    "many names of the same",
    "same god",
    "same light",
    "one truth",
    "one light",
    "we are all one",
    "all religions are",
    "all traditions are",
    "the same wisdom",
    "merge the traditions",
)

TOURIST_MARKERS = (
    "guest", "stranger", "visit", "visited", "road", "home", "borrowed",
    "footsteps", "passport", "window", "leave", "arrived", "journey",
)


def _content_tokens(text: str) -> list[str]:
    return [word for word in words(text) if word not in STOPWORDS and len(word) > 2]


def _concrete(text: str, lexicon: set[str]) -> set[str]:
    return _lexicon_hits(text, lexicon)


def _abstract(text: str, lexicon: set[str]) -> set[str]:
    return _lexicon_hits(text, lexicon)


def _lexicon_hits(text: str, lexicon: set[str]) -> set[str]:
    """Match words and simple plurals, so 'stars' finds the 'star' image."""
    hits: set[str] = set()
    for word in words(text):
        if word in lexicon:
            hits.add(word)
        elif word.endswith("s") and word[:-1] in lexicon:
            hits.add(word[:-1])
        elif word.endswith("es") and word[:-2] in lexicon:
            hits.add(word[:-2])
    return hits


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _stdev(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = _mean(values)
    return math.sqrt(_mean([(value - mean) ** 2 for value in values]))


@dataclass
class Critique:
    total: float
    components: dict[str, float]
    penalties: list[dict[str, object]]
    line_scores: list[dict[str, object]]
    weakest_line: dict[str, object]
    demands: list[str]
    notes: list[str]
    weights: dict[str, float] = field(default_factory=lambda: dict(WEIGHTS))

    def to_dict(self) -> dict[str, object]:
        return {
            "total": round(self.total, 2),
            "components": {key: round(value, 3) for key, value in self.components.items()},
            "weights": self.weights,
            "penalties": self.penalties,
            "line_scores": self.line_scores,
            "weakest_line": self.weakest_line,
            "demands": self.demands,
            "notes": self.notes,
        }


def critique(cosmology: Cosmology, poem: Poem) -> Critique:
    concrete_lex = {word.lower() for word in cosmology.concrete_words}
    abstract_lex = {word.lower() for word in cosmology.abstract_words}
    cliches = [phrase.lower() for phrase in cosmology.cliche]

    full = poem.text
    lower = full.lower()
    content_lines = [line for line in poem.lines if line.text.strip()]
    non_refrain = [line for line in content_lines if not line.is_refrain]
    images = _concrete(full, concrete_lex)
    abstract = _abstract(full, abstract_lex)
    cliche_hits = [phrase for phrase in cliches if phrase in lower]
    collapse_hits = [phrase for phrase in COLLAPSE_PHRASES if phrase in lower]
    sylls = [syllables(line.text) for line in non_refrain]
    turns = [line for line in non_refrain if has_turn(line.text)]

    emotional = _emotional(lower, images, turns, poem)
    imagery = _imagery(lower, images, abstract, cliche_hits, non_refrain, content_lines)
    musicality = _musicality(poem, sylls)
    coherence = _coherence(poem, cosmology, lower, turns, collapse_hits)
    economy = _economy(poem, abstract, cliche_hits)

    components = {
        "emotional_resonance": round(emotional, 3),
        "imagery": round(imagery, 3),
        "musicality": round(musicality, 3),
        "coherence": round(coherence, 3),
        "economy": round(economy, 3),
    }

    penalties = _penalties(
        poem, cosmology, content_lines, non_refrain, images, abstract,
        cliche_hits, collapse_hits, sylls, turns,
    )
    penalty_total = sum(float(item["amount"]) for item in penalties)
    weighted = sum(WEIGHTS[key] * components[key] for key in WEIGHTS)
    total = _clamp(weighted - penalty_total) * 100

    line_scores = _line_scores(poem, concrete_lex, abstract_lex, cliches)
    weakest = min(line_scores, key=lambda item: float(item["score"]))
    demands = _demands(poem, cosmology, components, weakest, cliche_hits, collapse_hits, images)
    notes = _notes(components, images, poem, line_scores)

    return Critique(
        total=round(total, 2),
        components=components,
        penalties=penalties,
        line_scores=line_scores,
        weakest_line=weakest,
        demands=demands,
        notes=notes,
    )


def _emotional(lower: str, images: set[str], turns: list, poem: Poem) -> float:
    first = bool(re.search(r"\b(i|me|my|mine|we|our)\b", lower))
    second = bool(re.search(r"\b(you|your|yours)\b", lower))
    address = any(marker in lower for marker in ("let ", "do not ", "come ", "look ", "listen"))
    question = "?" in lower
    score = 0.30
    score += 0.12 if first else 0.0
    score += 0.10 if second else 0.0
    score += 0.06 if address else 0.0
    score += 0.05 if question else 0.0
    score += min(0.24, len(images) * 0.03)
    score += min(0.08, len(turns) * 0.04)
    score += 0.05 if poem.refrain else 0.0
    if len(images) < 3:
        score -= 0.08
    return _clamp(score)


def _imagery(
    lower: str,
    images: set[str],
    abstract: set[str],
    cliche_hits: list[str],
    non_refrain: list,
    content_lines: list,
) -> float:
    tokens = _content_tokens(lower)
    distinct_ratio = len(set(tokens)) / max(1, len(tokens))
    score = 0.10
    score += 0.55 * min(1.0, len(images) / 9)
    score += 0.15 * distinct_ratio
    score += 0.10 if len(images) >= 3 else 0.0
    score += 0.05 if any(len(token) >= 7 for token in tokens) else 0.0
    score -= min(0.40, 0.10 * len(cliche_hits))
    score -= min(0.20, 0.04 * len(abstract))
    if non_refrain:
        last_words = words(non_refrain[-1].text)
        if last_words and last_words[-1] in abstract:
            score -= 0.15
    repeated = len(tokens) - len(set(tokens))
    score -= min(0.15, repeated / max(1, len(tokens)) * 0.20)
    return _clamp(score)


def _pair_rhymes(left, right) -> bool:
    if left.rhyme == right.rhyme and left.rhyme != "?":
        return True
    return rhymes(left.text, right.text)


def _musicality(poem: Poem, sylls: list[int]) -> float:
    if sylls:
        mean = _mean([float(value) for value in sylls])
        deviation = _stdev([float(value) for value in sylls])
        fit = _clamp(1.0 - abs(mean - 11.5) / 5.0)
        regularity = _clamp(1.0 - deviation / 3.5)
    else:
        fit = 0.0
        regularity = 0.0

    pairs = []
    for index, stanza in enumerate(poem.stanzas):
        if index < 3:
            pairs.append((stanza.lines[1], stanza.lines[3]))
        else:
            pairs.append((stanza.lines[0], stanza.lines[2]))
    satisfied = sum(1 for left, right in pairs if _pair_rhymes(left, right))
    rhyme_fraction = satisfied / len(pairs)

    texture = _mean([alliteration(line.text) for line in poem.lines if line.text])
    long_lines = sum(1 for value in sylls if value > 14)
    score = 0.15
    score += 0.35 * rhyme_fraction
    score += 0.25 * fit
    score += 0.15 * regularity
    score += 0.10 * texture
    score += 0.05 if poem.refrain else 0.0
    score -= min(0.20, 0.04 * long_lines)
    return _clamp(score)


def _coherence(
    poem: Poem,
    cosmology: Cosmology,
    lower: str,
    turns: list,
    collapse_hits: list[str],
) -> float:
    expected = (
        {"nothing", "strings"},
        {"cosmos", "life"},
        {"divine"},
        {"vessel", "return"},
    )
    covered = 0
    for index, allowed in enumerate(expected):
        stages = {line.stage for line in poem.stanzas[index].lines if line.stage != "unknown"}
        if stages & allowed:
            covered += 1
    score = 0.20 + 0.35 * (covered / 4)

    divine = [line for line in poem.lines if line.stage == "divine" and line.tradition]
    traditions = poem.traditions
    if poem.brief.lens == "tension":
        if len(traditions) >= 2:
            score += 0.20
        if len(traditions) >= 3:
            score += 0.05
        if len(traditions) < 2:
            score -= 0.12
    else:
        foreign = {
            line.tradition
            for line in divine
            if line.tradition not in {poem.brief.lens, "tension", None}
        }
        if divine and not foreign:
            score += 0.20
        if foreign:
            score -= 0.15
        if not divine:
            score -= 0.10

    if turns:
        score += 0.06
    if poem.refrain:
        score += 0.05

    if poem.brief.voice == "tourist":
        if any(marker in lower for marker in TOURIST_MARKERS):
            score += 0.08
        else:
            score -= 0.08
        if any(marker in lower for marker in ("made of", "universe looking", "stardust", "dust")):
            score += 0.04

    if collapse_hits:
        score -= 0.12 * len(collapse_hits)
    if len(traditions) > 1 and poem.brief.lens != "tension":
        score -= 0.10
    return _clamp(score)


def _economy(poem: Poem, abstract: set[str], cliche_hits: list[str]) -> float:
    token_count = len(words(poem.text))
    # Sixteen short lines live around 110-150 words. The earlier target of 88
    # punished every complete draft.
    length_fit = _clamp(1.0 - abs(token_count - 128) / 70)
    filler_hits = fillers(poem.text)
    filler_ratio = len(filler_hits) / max(1, token_count)
    tokens = _content_tokens(poem.text)
    repeats = len(tokens) - len(set(tokens))
    repetition = repeats / max(1, len(tokens))
    abstract_ratio = len(abstract) / max(1, len(set(tokens)))
    score = 0.30
    score += 0.35 * length_fit
    score += 0.20 * _clamp(1.0 - repetition * 3)
    score += 0.10 * _clamp(1.0 - filler_ratio * 20)
    score -= min(0.20, abstract_ratio * 0.25)
    score -= min(0.15, 0.05 * len(cliche_hits))
    return _clamp(score)


def _rhyme_fraction(poem: Poem) -> float:
    pairs = []
    for index, stanza in enumerate(poem.stanzas):
        if index < 3:
            pairs.append((stanza.lines[1], stanza.lines[3]))
        else:
            pairs.append((stanza.lines[0], stanza.lines[2]))
    return sum(1 for left, right in pairs if _pair_rhymes(left, right)) / len(pairs)


def _penalties(
    poem: Poem,
    cosmology: Cosmology,
    content_lines: list,
    non_refrain: list,
    images: set[str],
    abstract: set[str],
    cliche_hits: list[str],
    collapse_hits: list[str],
    sylls: list[int],
    turns: list,
) -> list[dict[str, object]]:
    penalties: list[dict[str, object]] = []
    if cliche_hits:
        penalties.append(
            {
                "reason": "cliché",
                "detail": ", ".join(sorted(set(cliche_hits))),
                "amount": min(0.25, 0.05 * len(set(cliche_hits))),
            }
        )
    if collapse_hits:
        penalties.append(
            {
                "reason": "syncretism collapse",
                "detail": ", ".join(sorted(set(collapse_hits))),
                "amount": min(0.24, 0.08 * len(set(collapse_hits))),
            }
        )
    if len(images) < 3:
        penalties.append(
            {
                "reason": "too few concrete images",
                "detail": f"{len(images)} found, 3 required",
                "amount": 0.12,
            }
        )
    if not turns and len(non_refrain) >= 8:
        penalties.append({"reason": "no turn", "detail": "no but/yet/still/or/until", "amount": 0.05})
    if non_refrain:
        last_words = words(non_refrain[-1].text)
        if last_words and last_words[-1] in abstract:
            penalties.append(
                {
                    "reason": "abstract ending",
                    "detail": last_words[-1],
                    "amount": 0.05,
                }
            )
    too_long = [value for value in sylls if value > 14]
    if too_long:
        penalties.append(
            {
                "reason": "unsayable lines",
                "detail": f"{len(too_long)} line(s) over 14 syllables",
                "amount": min(0.12, 0.02 * len(too_long)),
            }
        )
    empty = [line for line in poem.lines if not line.text.strip()]
    if empty:
        penalties.append(
            {
                "reason": "incomplete form",
                "detail": f"{len(poem.lines) - len(empty)} of 16 lines",
                "amount": min(0.24, 0.03 * len(empty)),
            }
        )

    divine = [line for line in poem.lines if line.stage == "divine" and line.tradition]
    if poem.brief.lens == "tension" and len(poem.traditions) < 2:
        penalties.append(
            {
                "reason": "doctrinal flattening",
                "detail": "tension lens needs at least two distinct traditions",
                "amount": 0.12,
            }
        )
    if poem.brief.lens != "tension":
        foreign = {
            line.tradition
            for line in divine
            if line.tradition not in {poem.brief.lens, "tension", None}
        }
        if foreign:
            penalties.append(
                {
                    "reason": "doctrinal leak",
                    "detail": ", ".join(sorted(foreign)),
                    "amount": 0.08,
                }
            )

    if poem.brief.voice == "tourist":
        lower = poem.text.lower()
        if not any(marker in lower for marker in TOURIST_MARKERS):
            penalties.append(
                {
                    "reason": "missing Tourist stance",
                    "detail": "no guest, road, stranger, or borrowed ground",
                    "amount": 0.05,
                }
            )
    return penalties


def _line_scores(
    poem: Poem,
    concrete_lex: set[str],
    abstract_lex: set[str],
    cliches: list[str],
) -> list[dict[str, object]]:
    counts: dict[str, int] = {}
    for line in poem.lines:
        for token in _content_tokens(line.text):
            counts[token] = counts.get(token, 0) + 1

    expected: dict[int, tuple[int, int]] = {}
    for index, stanza in enumerate(poem.stanzas):
        first = index * 4
        if index < 3:
            expected[first + 1] = (first + 1, first + 3)
            expected[first + 3] = (first + 1, first + 3)
        else:
            expected[first] = (first, first + 2)
            expected[first + 2] = (first, first + 2)

    lines = poem.lines
    output: list[dict[str, object]] = []
    for index, line in enumerate(lines):
        text = line.text
        if not text.strip():
            continue
        concrete = _concrete(text, concrete_lex)
        abstract = _abstract(text, abstract_lex)
        value = 0.55
        reasons: list[str] = []
        value += min(0.24, 0.08 * len(concrete))
        if not concrete:
            value -= 0.12
            reasons.append("no concrete image")
        if abstract:
            value -= min(0.20, 0.10 * len(abstract))
            reasons.append("leans on abstraction: " + ", ".join(sorted(abstract)))
        hits = [phrase for phrase in cliches if phrase in text.lower()]
        if hits:
            value -= 0.25
            reasons.append("cliché: " + ", ".join(hits))
        count = syllables(text)
        if count > 13:
            value -= min(0.20, 0.05 * (count - 13))
            reasons.append(f"{count} syllables, too long for one breath")
        if line.is_refrain:
            value += 0.15
        else:
            repeated = [token for token in _content_tokens(text) if counts.get(token, 0) > 2]
            if repeated:
                value -= 0.06
                reasons.append("repeats " + ", ".join(sorted(set(repeated))))
        if index in expected:
            partner_index = expected[index][0] if expected[index][1] == index else expected[index][1]
            if index < len(lines) and partner_index < len(lines):
                if not _pair_rhymes(line, lines[partner_index]):
                    value -= 0.12
                    reasons.append("does not answer its rhyme")
        output.append(
            {
                "line": index + 1,
                "text": text,
                "score": round(_clamp(value), 3),
                "reasons": reasons,
            }
        )
    if not output:
        output.append(
            {
                "line": 1,
                "text": "",
                "score": 0.0,
                "reasons": ["the poem is empty"],
            }
        )
    return output


def _demands(
    poem: Poem,
    cosmology: Cosmology,
    components: dict[str, float],
    weakest: dict[str, object],
    cliche_hits: list[str],
    collapse_hits: list[str],
    images: set[str],
) -> list[str]:
    demands: list[str] = []
    weakest_text = str(weakest.get("text", ""))
    weakest_reasons = weakest.get("reasons") or []
    reason = "; ".join(weakest_reasons) if weakest_reasons else "it carries no image and no turn"
    demands.append(
        f"Line {weakest['line']} is the weakest: “{weakest_text}” — {reason}. Replace it or cut it."
    )

    present = sum(1 for line in poem.lines if line.text.strip())
    if present < 16:
        demands.append(
            f"The form is sixteen lines in four quatrains; this draft has {present}. "
            "Finish it, or present it openly as a fragment rather than a complete poem."
        )

    if components["imagery"] < 0.62:
        demands.append(
            "There are too few things one can touch. Put a jar, a stone, a hand, or a light "
            "on the page and make it do something; do not explain the idea around it."
        )
    if components["musicality"] < 0.62:
        if _rhyme_fraction(poem) < 1.0:
            demands.append(
                "A rhyme is not answering. Fix the pair or cut it; do not cover the failure with slant."
            )
        else:
            demands.append(
                "The rhymes answer, but the lines are uneven under the breath. Count the syllables "
                "and even out the longest lines without sanding off the image."
            )
    if components["emotional_resonance"] < 0.62:
        demands.append(
            "The poem observes but never addresses anyone. Put a 'you', a 'we', or a direct "
            "request into the first quatrain."
        )
    if components["economy"] < 0.65:
        demands.append(
            f"Cut the filler. This draft is {len(words(poem.text))} words; sixteen short lines "
            "want roughly one hundred ten to one hundred fifty. Remove any line that only repeats."
        )
    if components["coherence"] < 0.68:
        if poem.brief.lens == "tension":
            demands.append(
                "At least two traditions must remain distinct. The Dao must not become a lord, "
                "nirvana must not become heaven, and the Lord must not become an impersonal fog."
            )
        elif poem.brief.lens == "dao":
            demands.append(
                "The Way has no ear for praise. Remove any hint of a personal lord who answers prayer."
            )
        elif poem.brief.lens == "buddha":
            demands.append(
                "Nirvana is not a throne. Remove any hint of a personal heaven or a self that survives unchanged."
            )
        else:
            demands.append(
                "The Lord is a person who speaks. Do not dissolve the Lord into an impersonal principle."
            )
    if poem.brief.voice == "tourist" and not any(
        marker in poem.text.lower() for marker in TOURIST_MARKERS
    ):
        demands.append(
            "The Tourist must be a guest, not a proprietor. Add a road, a loan, or a place called not-mine."
        )
    if cliche_hits:
        demands.append(
            "Remove the cliché: " + ", ".join(sorted(set(cliche_hits))) + ". Say the thing itself."
        )
    if collapse_hits:
        demands.append(
            "Do not reconcile the traditions: " + ", ".join(sorted(set(collapse_hits))) + "."
        )
    if len(images) < 3:
        demands.append("Name at least three concrete images before the refrain.")
    return demands


def _notes(
    components: dict[str, float],
    images: set[str],
    poem: Poem,
    line_scores: list[dict[str, object]],
) -> list[str]:
    notes: list[str] = []
    best = max(line_scores, key=lambda item: float(item["score"]))
    notes.append(f"Strongest line: {best['line']} — “{best['text']}”.")
    if len(images) >= 3:
        notes.append("Concrete images: " + ", ".join(sorted(images)[:8]) + ".")
    if poem.brief.lens == "tension" and len(poem.traditions) >= 2:
        notes.append("The disagreement survives: " + ", ".join(sorted(poem.traditions)) + ".")
    if components["musicality"] >= 0.70:
        notes.append("The quatrains scan and the rhymes answer.")
    if components["economy"] >= 0.70:
        notes.append("The draft is lean; few lines repeat themselves.")
    if not notes:
        notes.append("No component clears the bar yet.")
    return notes
