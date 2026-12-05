"""Quality-diversity archive.

The niche grid is a MAP-Elites archive. When ``ribs`` is installed we use its
``GridArchive`` as the elite acceptance rule (yoinked, not reimplemented). When
it is not installed — for example on a Python version without a numba wheel —
the same grid is kept with a small dict fallback so the engine still runs.

Niche = lens × tone × voice. The archive keeps the best poem per niche, so
wuwei does not collapse into one scalar "best poem".
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path

from .brief import LENSES
from .critic import Critique
from .model import Poem

try:  # yoinked: https://github.com/icaros-usc/pyribs
    from ribs.archives import GridArchive
except Exception:  # pragma: no cover - the fallback is the point
    GridArchive = None


@dataclass
class Archive:
    capacity: int = 0
    lens_values: tuple[str, ...] = LENSES
    tone_values: tuple[str, ...] = ("hymn", "oracle", "plain")
    voice_values: tuple[str, ...] = ("owner", "tourist", "witness")
    cells: dict[str, dict] = field(default_factory=dict)
    _grid: object | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if GridArchive is None or self.capacity <= 0:
            return
        try:
            self._grid = GridArchive(
                solution_dim=1,
                dims=[
                    len(self.lens_values),
                    len(self.tone_values),
                    len(self.voice_values),
                ],
                ranges=[
                    (0, len(self.lens_values) - 1),
                    (0, len(self.tone_values) - 1),
                    (0, len(self.voice_values) - 1),
                ],
                seed=0,
            )
        except Exception:
            self._grid = None

    @property
    def backend(self) -> str:
        return "ribs.GridArchive" if self._grid is not None else "dict fallback"

    @staticmethod
    def key(poem: Poem) -> str:
        return f"{poem.brief.lens}|{poem.brief.tone}|{poem.brief.voice}"

    def _measures(self, poem: Poem) -> list[int]:
        lens = self.lens_values.index(poem.brief.lens)
        tone = self.tone_values.index(poem.brief.tone)
        voice = self.voice_values.index(poem.brief.voice)
        return [lens, tone, voice]

    def offer(self, poem: Poem, critique: Critique) -> bool:
        key = self.key(poem)
        existing = self.cells.get(key)
        if existing is not None and float(existing["score"]) >= critique.total:
            return False

        if self._grid is not None:
            try:
                result = self._grid.add(
                    solution=[[critique.total]],
                    objective=[critique.total],
                    measures=[self._measures(poem)],
                )
                # ribs returns a status per solution: 0 = not inserted,
                # 1 = improved, 2 = new cell. Older versions return a bool.
                if isinstance(result, dict):
                    accepted = int(result["status"][0]) != 0
                else:
                    accepted = bool(result)
            except Exception:
                accepted = True
            if not accepted:
                return False

        self.cells[key] = {
            "key": key,
            "score": critique.total,
            "shelf": poem.brief.shelf.label,
            "lens": poem.brief.lens,
            "tone": poem.brief.tone,
            "voice": poem.brief.voice,
            "refrain": poem.refrain,
            "text": poem.text,
            "components": critique.components,
            "weakest_line": critique.weakest_line,
            "demands": critique.demands,
            "critique": critique.to_dict(),
        }
        return True

    @property
    def coverage(self) -> float:
        if self.capacity <= 0:
            return 0.0
        return len(self.cells) / self.capacity

    @property
    def qd_score(self) -> float:
        return round(sum(float(entry["score"]) for entry in self.cells.values()), 2)

    def best(self) -> dict | None:
        if not self.cells:
            return None
        return max(self.cells.values(), key=lambda entry: float(entry["score"]))

    def top(self, n: int = 5) -> list[dict]:
        return sorted(
            self.cells.values(), key=lambda entry: float(entry["score"]), reverse=True
        )[:n]

    def summary(self) -> dict[str, object]:
        best = self.best()
        return {
            "backend": self.backend,
            "cells_filled": len(self.cells),
            "capacity": self.capacity,
            "coverage": round(self.coverage, 3),
            "qd_score": self.qd_score,
            "best_score": round(float(best["score"]), 2) if best else None,
            "best_shelf": best["shelf"] if best else None,
            "best_text": best["text"] if best else None,
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "capacity": self.capacity,
            "dimensions": {
                "lens": list(self.lens_values),
                "tone": list(self.tone_values),
                "voice": list(self.voice_values),
            },
            "backend": self.backend,
            "summary": self.summary(),
            "cells": self.cells,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Archive":
        dims = data.get("dimensions", {})
        tone_values = tuple(dims.get("tone", ["hymn", "oracle", "plain"]))
        voice_values = tuple(dims.get("voice", ["owner", "tourist", "witness"]))
        return cls(
            capacity=int(data.get("capacity", 0)),
            tone_values=tone_values,
            voice_values=voice_values,
            cells=dict(data.get("cells", {})),
        )

    def save(self, path: str | Path) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(
            json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls, path: str | Path) -> "Archive":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def empty_archive(
    tones: tuple[str, ...] | list[str] | None = None,
    voices: tuple[str, ...] | list[str] | None = None,
) -> Archive:
    tone_values = tuple(sorted(tones or ("hymn", "oracle", "plain")))
    voice_values = tuple(sorted(voices or ("owner", "tourist", "witness")))
    return Archive(
        capacity=len(LENSES) * len(tone_values) * len(voice_values),
        tone_values=tone_values,
        voice_values=voice_values,
    )
