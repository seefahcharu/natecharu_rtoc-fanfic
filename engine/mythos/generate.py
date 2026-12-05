"""End-to-end generation: shelf -> brief -> candidates -> critic -> archive."""

from __future__ import annotations

from dataclasses import dataclass, field

from .archive import Archive, empty_archive
from .babel import coordinate_for
from .brief import PoeticBrief, compile_brief
from .critic import Critique, critique
from .data.lines import LINES as DEFAULT_LINES
from .form import assemble
from .seed import Cosmology


@dataclass
class GenerationResult:
    best_poem: object
    best_critique: Critique
    best_brief: PoeticBrief
    archive: Archive
    evaluated: int = 0
    improved: int = 0
    briefs: list[PoeticBrief] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "poem": self.best_poem.to_dict(),  # type: ignore[attr-defined]
            "critique": self.best_critique.to_dict(),
            "brief": self.best_brief.to_dict(),
            "archive": self.archive.summary(),
            "evaluated": self.evaluated,
            "improved": self.improved,
        }


def generate(
    cosmology: Cosmology,
    *,
    seed: int | str = 42,
    iterations: int = 24,
    candidates: int = 6,
    lens: str | None = None,
    tone: str | None = None,
    voice: str | None = None,
    archive: Archive | None = None,
    bank: tuple[dict, ...] | list[dict] | None = None,
) -> GenerationResult:
    line_bank = bank if bank is not None else DEFAULT_LINES
    archive = archive or empty_archive(
        tones=tuple(cosmology.tones),
        voices=tuple(voice for voice in cosmology.roles if voice != "cosmos"),
    )
    best_poem = None
    best_critique = None
    best_brief = None
    evaluated = 0
    improved = 0
    briefs: list[PoeticBrief] = []

    for iteration in range(iterations):
        coordinate = coordinate_for(f"{seed}:{iteration}")
        brief = compile_brief(
            cosmology, coordinate, lens=lens, tone=tone, voice=voice
        )
        briefs.append(brief)
        for candidate in range(candidates):
            poem = assemble(cosmology, brief, candidate=candidate, bank=line_bank)
            report = critique(cosmology, poem)
            evaluated += 1
            if best_critique is None or report.total > best_critique.total:
                best_poem, best_critique, best_brief = poem, report, brief
            if archive.offer(poem, report):
                improved += 1

    assert best_poem is not None and best_critique is not None and best_brief is not None
    return GenerationResult(
        best_poem=best_poem,
        best_critique=best_critique,
        best_brief=best_brief,
        archive=archive,
        evaluated=evaluated,
        improved=improved,
        briefs=briefs,
    )


def compose(
    cosmology: Cosmology,
    *,
    seed: int | str = 42,
    lens: str | None = None,
    tone: str | None = None,
    voice: str | None = None,
    candidates: int = 12,
    bank: tuple[dict, ...] | list[dict] | None = None,
) -> GenerationResult:
    return generate(
        cosmology,
        seed=seed,
        iterations=1,
        candidates=candidates,
        lens=lens,
        tone=tone,
        voice=voice,
        bank=bank,
    )
