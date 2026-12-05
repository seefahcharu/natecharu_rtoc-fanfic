"""Assemble the four-quatrain lyric with a refrain.

Form:

    stanza 1: x A x A     (nothing / strings)
    stanza 2: x A x A     (cosmos / life)
    stanza 3: x A x A     (the divine question)
    stanza 4: A x A R     (vessel / return, R = refrain)

Lower-case x means unrhymed but still scanned. The form is deliberately simpler
than a sonnet: it survives song, hymn, and spoken performance, and it is easy for
the critic to check without guessing.
"""

from __future__ import annotations

from collections import Counter
import random

from .brief import PoeticBrief
from .data.lines import LINES as DEFAULT_LINES
from .model import Line, Poem, Stanza
from .prosody import has_turn, rhyme_key
from .seed import Cosmology

STAGE_POOLS: tuple[tuple[str, ...], ...] = (
    ("nothing", "strings"),
    ("cosmos", "life"),
    ("divine",),
    ("vessel", "return"),
)


def _base_lines(
    cosmology: Cosmology,
    brief: PoeticBrief,
    bank: tuple[dict, ...] | list[dict],
) -> list[dict]:
    lines = []
    for raw in bank:
        voice = raw.get("voice")
        if voice and voice != brief.voice:
            continue
        lines.append(raw)
    return lines


def _pool_for(
    stanza_index: int,
    cosmology: Cosmology,
    brief: PoeticBrief,
    bank: tuple[dict, ...] | list[dict],
) -> list[dict]:
    stages = STAGE_POOLS[stanza_index]
    pool = [raw for raw in _base_lines(cosmology, brief, bank) if raw["stage"] in stages]
    if stanza_index != 2:
        return pool

    if brief.lens == "tension":
        return [raw for raw in pool if raw.get("tradition")]
    return [raw for raw in pool if raw.get("tradition") == brief.lens]


def _to_line(raw: dict) -> Line:
    return Line(
        text=raw["text"],
        stage=raw["stage"],
        tradition=raw.get("tradition"),
        rhyme=raw["rhyme"],
    )


def _rhyme_candidates(pool: list[dict], used: set[str], minimum: int = 2) -> list[str]:
    counts = Counter(raw["rhyme"] for raw in pool if raw["text"] not in used)
    return sorted(key for key, count in counts.items() if count >= minimum)


def _pick(
    rng: random.Random,
    pool: list[dict],
    used: set[str],
    *,
    rhyme: str | None = None,
    turn: bool | None = None,
    stage: str | None = None,
) -> dict | None:
    candidates = [raw for raw in pool if raw["text"] not in used]
    if rhyme is not None:
        candidates = [raw for raw in candidates if raw["rhyme"] == rhyme]
    if stage is not None:
        staged = [raw for raw in candidates if raw["stage"] == stage]
        if staged:
            candidates = staged
    if turn is True:
        turned = [raw for raw in candidates if has_turn(raw["text"])]
        if turned:
            candidates = turned
    if not candidates:
        return None
    return rng.choice(candidates)


def _build_xaxa(
    rng: random.Random,
    pool: list[dict],
    used: set[str],
    require_traditions: set[str] | None = None,
) -> list[Line]:
    keys = _rhyme_candidates(pool, used)
    if not keys:
        # Degenerate fallback: four distinct lines, no forced rhyme. The critic
        # will mark the missing music honestly.
        picked = []
        for raw in rng.sample([r for r in pool if r["text"] not in used], k=min(4, len(pool))):
            picked.append(raw)
            used.add(raw["text"])
        while len(picked) < 4:
            picked.append({"text": "[missing line]", "stage": "unknown", "rhyme": "?"})
        return [_to_line(raw) for raw in picked]

    key = rng.choice(keys)
    second = _pick(rng, pool, used, rhyme=key)
    if second is None:
        return _build_xaxa(rng, pool, used, require_traditions)
    used.add(second["text"])
    fourth = _pick(rng, pool, used, rhyme=key)
    if fourth is None:
        used.discard(second["text"])
        return _build_xaxa(rng, pool, used, require_traditions)
    used.add(fourth["text"])

    first = _pick(rng, pool, used, turn=False)
    if first is None:
        first = _pick(rng, pool, used)
    if first is None:
        first = {"text": "[missing line]", "stage": "unknown", "rhyme": "?"}
    used.add(first["text"])

    third = _pick(rng, pool, used, turn=True)
    if third is None:
        third = _pick(rng, pool, used)
    if third is None:
        third = {"text": "[missing line]", "stage": "unknown", "rhyme": "?"}
    used.add(third["text"])

    if require_traditions:
        present = {
            raw.get("tradition")
            for raw in (first, second, third, fourth)
            if raw.get("tradition") in require_traditions
        }
        if len(present) < 2:
            candidates = [
                raw
                for raw in pool
                if raw["text"] not in used - {first["text"]}
                and raw.get("tradition") in require_traditions
                and raw.get("tradition") not in present
            ]
            if candidates:
                replacement = rng.choice(candidates)
                used.discard(first["text"])
                used.add(replacement["text"])
                first = replacement

    return [_to_line(first), _to_line(second), _to_line(third), _to_line(fourth)]


def _build_axar(
    rng: random.Random, pool: list[dict], used: set[str], refrain: str
) -> list[Line]:
    available = [raw for raw in pool if raw["text"] not in used]
    stage_sets: dict[str, set[str]] = {}
    for raw in available:
        stage_sets.setdefault(raw["rhyme"], set()).add(raw["stage"])
    spanning = sorted(key for key, stages in stage_sets.items() if len(stages) >= 2)
    keys = _rhyme_candidates(pool, used)
    preferred = [key for key in keys if key in spanning]
    key = rng.choice(preferred or keys or ["?"])

    first = _pick(rng, pool, used, rhyme=key, stage="vessel")
    if first is None:
        first = _pick(rng, pool, used, rhyme=key)
    if first is None:
        first = _pick(rng, pool, used, turn=False)
    if first is None:
        first = {"text": "[missing line]", "stage": "unknown", "rhyme": "?"}
    used.add(first["text"])

    third = _pick(rng, pool, used, rhyme=key, stage="return")
    if third is None:
        third = _pick(rng, pool, used, rhyme=key)
    if third is None:
        third = _pick(rng, pool, used, turn=True)
    if third is None:
        third = {"text": "[missing line]", "stage": "unknown", "rhyme": "?"}
    used.add(third["text"])

    second = _pick(rng, pool, used, turn=True)
    if second is None:
        second = _pick(rng, pool, used)
    if second is None:
        second = {"text": "[missing line]", "stage": "unknown", "rhyme": "?"}
    used.add(second["text"])

    return [
        _to_line(first),
        _to_line(second),
        _to_line(third),
        Line(
            text=refrain,
            stage="return",
            tradition="refrain",
            rhyme=rhyme_key(refrain),
            is_refrain=True,
        ),
    ]


def assemble(
    cosmology: Cosmology,
    brief: PoeticBrief,
    *,
    candidate: int = 0,
    bank: tuple[dict, ...] | list[dict] = DEFAULT_LINES,
) -> Poem:
    rng = random.Random(f"{brief.seed}:{candidate}:{brief.voice}:{brief.lens}")
    used: set[str] = set()
    stanzas: list[Stanza] = []

    for stanza_index in range(3):
        pool = _pool_for(stanza_index, cosmology, brief, bank)
        require = {"dao", "buddha", "christ"} if stanza_index == 2 and brief.lens == "tension" else None
        stanzas.append(
            Stanza(
                lines=tuple(_build_xaxa(rng, pool, used, require_traditions=require)),
                scheme="XAXA",
            )
        )

    pool = _pool_for(3, cosmology, brief, bank)
    stanzas.append(Stanza(lines=tuple(_build_axar(rng, pool, used, brief.refrain)), scheme="ABAC"))

    return Poem(
        brief=brief,
        stanzas=tuple(stanzas),
        meta={"candidate": candidate, "shelf": brief.shelf.label},
    )


def assemble_candidates(
    cosmology: Cosmology,
    brief: PoeticBrief,
    n: int,
    *,
    bank: tuple[dict, ...] | list[dict] = DEFAULT_LINES,
) -> list[Poem]:
    return [assemble(cosmology, brief, candidate=index, bank=bank) for index in range(n)]
