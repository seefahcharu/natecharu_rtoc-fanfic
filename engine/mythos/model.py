"""Poem data structures shared by the assembler, critic, archive, and output."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .brief import PoeticBrief


@dataclass(frozen=True)
class Line:
    text: str
    stage: str
    tradition: str | None = None
    rhyme: str = "?"
    is_refrain: bool = False


@dataclass(frozen=True)
class Stanza:
    lines: tuple[Line, ...]
    scheme: str


@dataclass(frozen=True)
class Poem:
    brief: PoeticBrief
    stanzas: tuple[Stanza, ...]
    meta: dict[str, object] = field(default_factory=dict)

    @property
    def lines(self) -> tuple[Line, ...]:
        return tuple(line for stanza in self.stanzas for line in stanza.lines)

    @property
    def text(self) -> str:
        return "\n\n".join(
            "\n".join(line.text for line in stanza.lines if line.text.strip())
            for stanza in self.stanzas
        ).strip()

    @property
    def traditions(self) -> set[str]:
        return {
            line.tradition
            for line in self.lines
            if line.tradition and line.tradition not in {"tension", "refrain"}
        }

    @property
    def refrain(self) -> str:
        for line in self.lines:
            if line.is_refrain:
                return line.text
        return ""

    @property
    def numbered_lines(self) -> list[tuple[int, Line]]:
        return list(enumerate(self.lines, start=1))

    def to_dict(self) -> dict[str, object]:
        return {
            "shelf": self.brief.shelf.label,
            "lens": self.brief.lens,
            "tone": self.brief.tone,
            "refrain": self.refrain,
            "stanzas": [
                {
                    "scheme": stanza.scheme,
                    "lines": [
                        {
                            "text": line.text,
                            "stage": line.stage,
                            "tradition": line.tradition,
                            "rhyme": line.rhyme,
                            "refrain": line.is_refrain,
                        }
                        for line in stanza.lines
                    ],
                }
                for stanza in self.stanzas
            ],
            "text": self.text,
        }


def poem_from_text(brief: PoeticBrief, text: str) -> Poem:
    """Parse arbitrary text (for example LLM output) into a Poem for the critic."""
    from .prosody import rhyme_key

    blocks = [block.strip() for block in text.strip().split("\n\n") if block.strip()]
    stanzas: list[Stanza] = []
    for index, block in enumerate(blocks[:4]):
        raw_lines = [line.strip(" -\t") for line in block.splitlines() if line.strip()]
        lines: list[Line] = []
        for line in raw_lines[:4]:
            is_refrain = line == brief.refrain
            lines.append(
                Line(
                    text=line,
                    stage="unknown",
                    tradition=("refrain" if is_refrain else None),
                    rhyme=rhyme_key(line),
                    is_refrain=is_refrain,
                )
            )
        while len(lines) < 4:
            lines.append(Line(text="", stage="unknown", rhyme="?"))
        scheme = "ABAC" if index == 3 else "XAXA"
        stanzas.append(Stanza(lines=tuple(lines), scheme=scheme))
    while len(stanzas) < 4:
        stanzas.append(
            Stanza(
                lines=tuple(Line(text="", stage="unknown", rhyme="?") for _ in range(4)),
                scheme="XAXA",
            )
        )
    return Poem(brief=brief, stanzas=tuple(stanzas), meta={"source": "text"})


def iter_stanzas(poem: Poem) -> Iterable[Stanza]:
    return poem.stanzas
