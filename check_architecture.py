#!/usr/bin/env python3
"""Audit the novel's coverage of the eight-book lattice.

The semantic codex (book-combinatorics.json) can hold every subset and every
cover. This script answers a different question: which parts of that codex has
the prose actually inhabited, and is the chapter codex internally consistent?

It writes:
  architecture-coverage.json
  architecture-coverage.md

It does not judge prose quality. It checks structure.
"""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRAPH = ROOT / "book-graph.json"
COMBINATORICS = ROOT / "book-combinatorics.json"
CHAPTER_CODEX = ROOT / "chapter-codex.json"
IDEA_DENSITY = ROOT / "idea-density.json"
OUT_JSON = ROOT / "architecture-coverage.json"
OUT_MD = ROOT / "architecture-coverage.md"


def subset_key(books: list[str], order: dict[str, int]) -> str:
    if not books:
        return "empty"
    return "+".join(sorted(books, key=order.__getitem__))


def pair_key(a: str, b: str, order: dict[str, int]) -> str:
    first, second = sorted((a, b), key=order.__getitem__)
    return f"{first}|{second}"


def main() -> None:
    graph = json.loads(GRAPH.read_text())
    combinatorics = json.loads(COMBINATORICS.read_text())
    codex = json.loads(CHAPTER_CODEX.read_text())
    density = json.loads(IDEA_DENSITY.read_text())

    ids = [node["id"] for node in graph["nodes"]]
    order = {book_id: index for index, book_id in enumerate(ids)}
    labels = {node["id"]: node["book"] for node in graph["nodes"]}
    subsets = {subset["id"]: subset for subset in combinatorics["subsets"]}
    cover_keys = {
        tuple(sorted((cover["source"], cover["target"])))
        for cover in combinatorics["covers"]
    }
    density_by_file = {chapter["file"]: chapter for chapter in density["chapters"]}
    valid_pairs = {
        pair_key(a, b, order) for a, b in combinations(ids, 2)
    }

    errors: list[str] = []
    warnings: list[str] = []
    chapters = codex["chapters"]

    seen_files = set()
    for chapter in chapters:
        path = ROOT / chapter["file"]
        if chapter["status"] == "drafted" and not path.exists():
            errors.append(f"drafted chapter is missing: {chapter['file']}")
        if chapter["file"] in seen_files:
            errors.append(f"chapter appears twice: {chapter['file']}")
        seen_files.add(chapter["file"])

        for book_id in chapter["active"] + chapter["mentioned"]:
            if book_id not in ids:
                errors.append(f"{chapter['file']}: unknown book id {book_id}")
        if not set(chapter["active"]).issubset(set(chapter["mentioned"])):
            errors.append(f"{chapter['file']}: active books must also be mentioned")

        active_id = subset_key(chapter["active"], order)
        mentioned_id = subset_key(chapter["mentioned"], order)
        chapter["active_subset_id"] = active_id
        chapter["mentioned_subset_id"] = mentioned_id
        if active_id not in subsets:
            errors.append(f"{chapter['file']}: no lattice node {active_id}")
        if mentioned_id not in subsets:
            errors.append(f"{chapter['file']}: no lattice node {mentioned_id}")

        if chapter["status"] == "drafted" and chapter["file"] in density_by_file:
            measured = density_by_file[chapter["file"]]
            if set(chapter["active"]) != set(measured["books"]):
                errors.append(
                    f"{chapter['file']}: codex active set does not match idea-density "
                    f"({sorted(chapter['active'])} vs {sorted(measured['books'])})"
                )
            if set(chapter["mentioned"]) != set(measured["mentioned_books"]):
                errors.append(
                    f"{chapter['file']}: codex mentioned set does not match idea-density "
                    f"({sorted(chapter['mentioned'])} vs {sorted(measured['mentioned_books'])})"
                )

        for move in chapter["enters"] + chapter["exits"]:
            before = move["from"]
            after = move["to"]
            book_id = move["book"]
            if before not in subsets:
                errors.append(f"{chapter['file']}: unknown source subset {before}")
            if after not in subsets:
                errors.append(f"{chapter['file']}: unknown target subset {after}")
            before_books = set(subsets[before]["books"]) if before in subsets else set()
            after_books = set(subsets[after]["books"]) if after in subsets else set()
            if before_books ^ after_books != {book_id}:
                errors.append(
                    f"{chapter['file']}: move {before} -> {after} does not add/remove "
                    f"exactly {book_id}"
                )
            if tuple(sorted((before, after))) not in cover_keys:
                errors.append(f"{chapter['file']}: {before} -> {after} is not a cover")

        for item in chapter["pair_focus"]:
            if item not in valid_pairs:
                errors.append(f"{chapter['file']}: unknown pair focus {item}")

    drafted = [chapter for chapter in chapters if chapter["status"] == "drafted"]
    planned = [chapter for chapter in chapters if chapter["status"] == "planned"]

    active_books = sorted(
        {book_id for chapter in drafted for book_id in chapter["active"]},
        key=order.__getitem__,
    )
    planned_books = sorted(
        {book_id for chapter in planned for book_id in chapter["active"]},
        key=order.__getitem__,
    )
    active_pairs = sorted(
        {
            pair_key(a, b, order)
            for chapter in drafted
            for a, b in combinations(chapter["active"], 2)
        }
    )
    focused_pairs = sorted(
        {pair for chapter in drafted for pair in chapter["pair_focus"]}
    )
    drafted_subsets = sorted(
        {
            chapter["active_subset_id"]
            for chapter in drafted
        }
        | {
            chapter["mentioned_subset_id"]
            for chapter in drafted
        }
    )
    planned_subsets = sorted(
        {
            chapter["active_subset_id"]
            for chapter in planned
        }
    )
    drafted_covers = sorted(
        {
            tuple(sorted((move["from"], move["to"])))
            for chapter in drafted
            for move in chapter["enters"] + chapter["exits"]
        }
    )
    planned_covers = sorted(
        {
            tuple(sorted((move["from"], move["to"])))
            for chapter in planned
            for move in chapter["enters"] + chapter["exits"]
        }
    )

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    by_rank = {str(rank): 0 for rank in range(9)}
    for subset in combinatorics["subsets"]:
        by_rank[str(subset["rank"])] += 1

    payload = {
        "title": "RToC Architecture Coverage",
        "principle": (
            "The semantic codex holds all 256 subsets and 1,024 covers. "
            "The prose must inhabit enough of it to make every book, pair, "
            "jurisdiction, and turn reachable."
        ),
        "structural": {
            "books": len(ids),
            "pairs": len(valid_pairs),
            "subsets": len(subsets),
            "nonempty_subsets": len(subsets) - 1,
            "covers": len(combinatorics["covers"]),
            "by_rank": by_rank,
        },
        "codex": {
            "subsets_with_semantics": len(subsets),
            "subsets_total": len(subsets),
            "covers_with_semantics": len(combinatorics["covers"]),
            "covers_total": len(combinatorics["covers"]),
        },
        "prose": {
            "drafted_chapters": len(drafted),
            "planned_chapters": len(planned),
            "active_books": active_books,
            "active_book_labels": [labels[book_id] for book_id in active_books],
            "planned_active_books": planned_books,
            "active_pairs": active_pairs,
            "active_pair_count": len(active_pairs),
            "focused_pairs": focused_pairs,
            "focused_pair_count": len(focused_pairs),
            "unique_subsets_on_page": drafted_subsets,
            "unique_subset_count": len(drafted_subsets),
            "planned_subsets": planned_subsets,
            "covers_on_page": [" -> ".join(pair) for pair in drafted_covers],
            "cover_on_page_count": len(drafted_covers),
            "planned_covers": [" -> ".join(pair) for pair in planned_covers],
            "planned_cover_count": len(planned_covers),
        },
        "warnings": warnings,
        "chapters": [
            {
                "number": chapter["number"],
                "file": chapter["file"],
                "title": chapter["title"],
                "status": chapter["status"],
                "active_subset_id": chapter["active_subset_id"],
                "mentioned_subset_id": chapter["mentioned_subset_id"],
                "active_rank": subsets[chapter["active_subset_id"]]["rank"],
                "active_arguments": subsets[chapter["active_subset_id"]][
                    "argument_load"
                ],
                "covers": [
                    f"{move['from']} -> {move['to']}"
                    for move in chapter["enters"] + chapter["exits"]
                ],
                "pair_focus": chapter["pair_focus"],
                "cost": chapter["cost"],
            }
            for chapter in chapters
        ],
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    lines = [
        "# Architecture Coverage",
        "",
        "> Generated by `check_architecture.py`. Do not edit by hand.",
        "",
        "## Structural completeness",
        "",
        "| Object | Covered | Total |",
        "| --- | --- | --- |",
        f"| Books | {len(ids)} | {len(ids)} |",
        f"| Pairs | {len(valid_pairs)} | {len(valid_pairs)} |",
        f"| Subsets | {len(subsets)} | {len(subsets)} |",
        f"| Covers | {len(combinatorics['covers'])} | {len(combinatorics['covers'])} |",
        "",
        "## Prose reach",
        "",
        "| Measure | Count |",
        "| --- | --- |",
        f"| Drafted chapters | {len(drafted)} |",
        f"| Planned chapters | {len(planned)} |",
        f"| Active books in prose | {len(active_books)} / {len(ids)} |",
        f"| Active pairs in prose | {len(active_pairs)} / {len(valid_pairs)} |",
        f"| Focused pairs in prose | {len(focused_pairs)} / {len(valid_pairs)} |",
        f"| Unique subsets on page | {len(drafted_subsets)} / {len(subsets)} |",
        f"| Covers traversed on page | {len(drafted_covers)} / {len(combinatorics['covers'])} |",
        "",
        "The subset and cover denominators are the semantic codex, not the chapter count. "
        "The codex is complete; the prose is a route through it.",
        "",
        "## Chapter routes",
        "",
        "| # | Chapter | Status | Active subset | Rank | Args | Covers | Pair focus |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for chapter in chapters:
        active_id = chapter["active_subset_id"]
        subset = subsets[active_id]
        covers = chapter["enters"] + chapter["exits"]
        lines.append(
            "| {number} | {title} | {status} | `{active}` | {rank} | {args} | {covers} | {pairs} |".format(
                number=chapter["number"],
                title=chapter["title"],
                status=chapter["status"],
                active=active_id,
                rank=subset["rank"],
                args=subset["argument_load"],
                covers=len(covers),
                pairs=", ".join(chapter["pair_focus"]) or "—",
            )
        )

    lines.extend(
        [
            "",
            "## Warnings",
            "",
            *([f"- {warning}" for warning in warnings] or ["- None."]),
            "",
            "## Audit",
            "",
            "```bash",
            "python3 analyze_idea_density.py",
            "python3 check_architecture.py",
            "```",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n")

    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")
    print(
        f"{len(drafted)} drafted / {len(planned)} planned; "
        f"{len(active_books)}/{len(ids)} books active; "
        f"{len(active_pairs)}/{len(valid_pairs)} pairs active; "
        f"{len(focused_pairs)}/{len(valid_pairs)} pairs focused; "
        f"{len(drafted_subsets)}/{len(subsets)} subsets on page; "
        f"{len(drafted_covers)}/{len(combinatorics['covers'])} covers on page."
    )


if __name__ == "__main__":
    main()
