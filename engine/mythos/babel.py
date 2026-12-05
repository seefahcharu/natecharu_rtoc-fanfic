"""A lazy Library of Babel index.

The library is not stored. A shelf coordinate is a deterministic hash, and the
hash is compiled into a generation brief. This mirrors Borges's library without
materializing the books: every coordinate exists, and every shelf is one short
computation away.

It also gives the generator a reproducible source of variation: shelf h4-w2-s17
always produces the same brief, on any machine, without a database.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json


def _digest(text: str) -> bytes:
    return hashlib.blake2b(text.encode("utf-8"), digest_size=32).digest()


def _int_at(text: str, offset: int, modulo: int) -> int:
    data = _digest(text)
    value = int.from_bytes(data[offset : offset + 4], "big")
    return value % modulo


@dataclass(frozen=True)
class Coordinate:
    hexagon: int
    wall: int
    shelf: int
    book: int
    page: int

    @property
    def label(self) -> str:
        return f"h{self.hexagon:04d}-w{self.wall}-s{self.shelf:02d}-b{self.book:04d}-p{self.page:03d}"

    def to_dict(self) -> dict[str, object]:
        return {
            "hexagon": self.hexagon,
            "wall": self.wall,
            "shelf": self.shelf,
            "book": self.book,
            "page": self.page,
            "label": self.label,
        }

    @classmethod
    def from_label(cls, label: str) -> "Coordinate":
        parts = label.split("-")
        if len(parts) != 5:
            raise ValueError(f"bad shelf label: {label!r}")
        return cls(
            hexagon=int(parts[0][1:]),
            wall=int(parts[1][1:]),
            shelf=int(parts[2][1:]),
            book=int(parts[3][1:]),
            page=int(parts[4][1:]),
        )


# A deliberately small but non-trivial library. One hexagon holds 4 walls, each
# wall 32 shelves, each shelf 64 books, each book 128 pages. That is already
# 1,048,576 distinct briefs, all reachable by hash.
WALLS = 4
SHELVES = 32
BOOKS = 64
PAGES = 128


def coordinate_for(seed: int | str) -> Coordinate:
    key = f"mythos:{seed}"
    return Coordinate(
        hexagon=_int_at(key + ":h", 0, 4096),
        wall=1 + _int_at(key + ":w", 4, WALLS),
        shelf=1 + _int_at(key + ":s", 8, SHELVES),
        book=1 + _int_at(key + ":b", 12, BOOKS),
        page=1 + _int_at(key + ":p", 16, PAGES),
    )


def seed_for(coordinate: Coordinate) -> int:
    return int.from_bytes(_digest(coordinate.label)[:8], "big")


def coordinate_json(coordinate: Coordinate) -> str:
    return json.dumps(coordinate.to_dict(), indent=2, ensure_ascii=False)
