#!/usr/bin/env python3
"""Build a semantic Boolean lattice of the eight RToC books.

The base book graph has 8 nodes and 28 pairwise edges. This script expands it
into every subset of the eight books: 2^8 = 256 nodes, including the empty set.
Edges are cover relations: one book added or removed. There are 8 * 2^7 = 1,024
of them.

Every subset is a jurisdiction, not a bag of ids. Every cover is an event: a
book asserts, an existing book resists, or a book is subtracted. The generated
JSON therefore stores jurisdiction names, internal arguments, scene prompts,
and the cost of each reverse move.
"""

from __future__ import annotations

import json
import math
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRAPH = ROOT / "book-graph.json"
OUT = ROOT / "book-combinatorics.json"

SHORT = {
    "bible": "Bible",
    "quran": "Quran",
    "tripitaka": "Tripitaka",
    "gita": "Gita",
    "avesta": "Avesta",
    "edda": "Edda",
    "popol": "Popol Vuh",
    "tao": "Tao",
}

RANK_NAMES = {
    0: "The Unindexed",
    1: "Exposition",
    2: "Argument",
    3: "Crisis",
    4: "Council",
    5: "Majority Claim",
    6: "Siege",
    7: "The Palace Ledger",
    8: "The Total Library",
}

SEMANTICS = {
    "bible": {
        "verb": "addresses",
        "participle": "addressed",
        "sphere": "personhood",
        "object": "the person",
        "question": "Can love address a person without owning them?",
        "scene": "A voice says I am and the room answers as a creature.",
        "entering": "Personal address is imposed; the jurisdiction is asked to answer as a creature.",
        "leaving": "Personal address withdraws; the room keeps its shape but loses its Addressee.",
        "price": "forgive the unforgivable, or the book closes",
    },
    "quran": {
        "verb": "recites",
        "participle": "recited",
        "sphere": "unity",
        "object": "the One",
        "question": "Can multiplicity be collapsed without being destroyed?",
        "scene": "Recitation collapses the local gods into named things.",
        "entering": "Recitation is imposed; multiplicity loses its hold on the room.",
        "leaving": "Recitation ceases; the many names creep back into the room.",
        "price": "submit, not command",
    },
    "tripitaka": {
        "verb": "empties",
        "participle": "emptied",
        "sphere": "emptiness",
        "object": "the self",
        "question": "Who is left to suffer when the self is not found?",
        "scene": "The self is tested and not found; suffering loses its owner.",
        "entering": "Emptiness is imposed; the self that would own the jurisdiction is not found.",
        "leaving": "Emptiness withdraws; a self hurries back to claim the room.",
        "price": "lose the ability to want",
    },
    "gita": {
        "verb": "acts upon",
        "participle": "acted upon",
        "sphere": "action",
        "object": "the field",
        "question": "Can action be duty when its fruits are refused?",
        "scene": "The sword is drawn and the hand is judged by duty, not by outcome.",
        "entering": "Duty is imposed; the jurisdiction becomes a field of action.",
        "leaving": "Duty withdraws; action remains but has no field.",
        "price": "act even when action is wrong",
    },
    "avesta": {
        "verb": "separates",
        "participle": "separated",
        "sphere": "truth",
        "object": "the lie",
        "question": "Can truth burn the lie without burning the liar?",
        "scene": "Fire separates truth from lie; the label will not burn clean.",
        "entering": "Truth-testing is imposed; the lie begins to burn.",
        "leaving": "The fire goes out; the lie survives untested.",
        "price": "choose absolutely",
    },
    "edda": {
        "verb": "dooms",
        "participle": "doomed",
        "sphere": "fate",
        "object": "the doom",
        "question": "Can a doom be survived without being redeemed?",
        "scene": "A rune is carved; the doom becomes meaningful before it is escaped.",
        "entering": "Doom is imposed; the jurisdiction receives a fate it cannot avert.",
        "leaving": "Doom withdraws; survival remains with no story to justify it.",
        "price": "every rune costs a real sacrifice",
    },
    "popol": {
        "verb": "retells",
        "participle": "retold",
        "sphere": "narrative",
        "object": "the story",
        "question": "If the world is a story, who is allowed to revise it?",
        "scene": "A story is told and the origin changes in the telling.",
        "entering": "Retelling is imposed; origins become editable.",
        "leaving": "The story stops; silence breaks the world's continuity.",
        "price": "become a character in someone else's story",
    },
    "tao": {
        "verb": "subtracts",
        "participle": "subtracted",
        "sphere": "namelessness",
        "object": "the name",
        "question": "What remains when the name is removed?",
        "scene": "The book removes the name; the thing remains but the ledger goes blank.",
        "entering": "Subtraction is imposed; the name that held the jurisdiction together is removed.",
        "leaving": "Subtraction withdraws; the name returns and the ledger has a row again.",
        "price": "every subtraction removes a word from his identity",
    },
}


def label(book: str) -> str:
    return SHORT.get(book, book)


def fmt_list(items: list[str]) -> str:
    if not items:
        return "nothing"
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def make_id(books: list[str], order: dict[str, int]) -> str:
    if not books:
        return "empty"
    return "+".join(sorted(books, key=order.__getitem__))


def edge_key(a: str, b: str) -> frozenset[str]:
    return frozenset((a, b))


TAO_FOCUS_ORDER = (
    "tripitaka",
    "bible",
    "quran",
    "gita",
    "avesta",
    "edda",
    "popol",
)


def focus_pair(books: list[str]) -> tuple[str, str] | None:
    """Choose the argument a scene must foreground.

    Tao is the protagonist's destabilizer, so any subset containing it is read
    through a Tao edge. The Tao/Tripitaka edge comes first because it is the
    chapter-four test: two emptinesses that do not agree. Otherwise the
    earliest canonical pair governs.
    """
    if len(books) < 2:
        return None
    if "tao" in books:
        other = next(book for book in TAO_FOCUS_ORDER if book in books)
        return "tao", other
    return books[0], books[1]


def jurisdiction_name(books: list[str], ids: list[str]) -> str:
    if not books:
        return "The Unindexed"
    if len(books) == 1:
        return f"The {label(books[0])} Alone"
    if len(books) == len(ids):
        return "The Total Library"
    missing = [book for book in ids if book not in books]
    if len(books) == len(ids) - 1:
        return f"The Seven-Book Ledger without {label(missing[0])}"
    if len(books) == 2:
        return f"{label(books[0])} / {label(books[1])}"
    return f"The {len(books)}-Book Council: {fmt_list([label(b) for b in books])}"


def main() -> None:
    graph = json.loads(GRAPH.read_text())
    nodes = graph["nodes"]
    ids = [node["id"] for node in nodes]
    order = {book_id: index for index, book_id in enumerate(ids)}
    if len(ids) != 8:
        raise SystemExit(f"expected 8 base books, found {len(ids)}")
    if set(ids) != set(SEMANTICS):
        raise SystemExit("base book ids do not match semantic profiles")

    edges = {
        edge_key(item["source"], item["target"]): item
        for item in graph["edges"]
    }
    if len(edges) != 28:
        raise SystemExit(f"expected 28 pairwise edges, found {len(edges)}")

    base_books = []
    for node in nodes:
        book_id = node["id"]
        profile = SEMANTICS[book_id]
        base_books.append(
            {
                "id": book_id,
                "label": label(book_id),
                "book": node["book"],
                "carrier": node["carrier"],
                "faction": node["faction"],
                "domain": node["domain"],
                "claim": node["claim"],
                "limit": node["limit"],
                "cost": node["cost"],
                "anchor": node["anchor"],
                "sphere": profile["sphere"],
                "verb": profile["verb"],
                "participle": profile["participle"],
                "object": profile["object"],
                "question": profile["question"],
                "entering": profile["entering"],
                "leaving": profile["leaving"],
            }
        )

    subsets = []
    for size in range(len(ids) + 1):
        for combo in combinations(ids, size):
            books = list(combo)
            arguments = []
            for a, b in combinations(books, 2):
                edge = edges[edge_key(a, b)]
                arguments.append(
                    {
                        "pair": [a, b],
                        "label": f"{label(a)} / {label(b)}",
                        "relation": edge["relation"],
                        "fault_line": edge["fault_line"],
                        "scene": edge["scene"],
                    }
                )

            if not books:
                state = "No book is asserting; reality is unindexed."
                question = "What is left when no book answers?"
                prompt = (
                    "Stage the pause before assertion. The Palace has no row "
                    "for this room, so nothing in it can be filed."
                )
                focus = None
            elif len(books) == 1:
                book_id = books[0]
                profile = SEMANTICS[book_id]
                state = f"Reality is being {profile['participle']}: {profile['object']} is in question."
                question = profile["question"]
                prompt = profile["scene"]
                focus = None
            else:
                state = "Reality is being " + fmt_list(
                    [SEMANTICS[b]["participle"] for b in books]
                ) + " at once."
                a, b = focus_pair(books)  # type: ignore[misc]
                edge = edges[edge_key(a, b)]
                question = edge["fault_line"]
                prompt = edge["scene"]
                if len(books) > 2:
                    prompt += " The other books are witnesses; do not resolve them."
                focus = {
                    "pair": [a, b],
                    "label": f"{label(a)} / {label(b)}",
                    "relation": edge["relation"],
                    "fault_line": edge["fault_line"],
                    "scene": edge["scene"],
                }

            jurisdiction = jurisdiction_name(books, ids)
            if len(books) == 2:
                edge = edges[edge_key(books[0], books[1])]
                jurisdiction = f"{jurisdiction}: {edge['relation']}"

            subsets.append(
                {
                    "id": make_id(books, order),
                    "rank": size,
                    "rank_name": RANK_NAMES[size],
                    "books": books,
                    "label": "∅" if not books else " + ".join(label(b) for b in books),
                    "jurisdiction": jurisdiction,
                    "excluded": [book for book in ids if book not in books],
                    "state": state,
                    "governing_question": question,
                    "scene_prompt": prompt,
                    "focus": focus,
                    "argument_load": len(arguments),
                    "argument_density": round(len(arguments) / 28, 4),
                    "internal_arguments": arguments,
                }
            )

    by_id = {subset["id"]: subset for subset in subsets}
    covers = []
    for subset in subsets:
        if subset["rank"] == len(ids):
            continue
        for book in ids:
            if book in subset["books"]:
                continue
            target_books = subset["books"] + [book]
            target = make_id(target_books, order)
            before = by_id[subset["id"]]
            after = by_id[target]
            profile = SEMANTICS[book]

            if before["books"]:
                if "tao" in before["books"]:
                    resistor = "tao"
                elif book == "tao":
                    resistor = next(
                        existing
                        for existing in TAO_FOCUS_ORDER
                        if existing in before["books"]
                    )
                else:
                    resistor = before["books"][0]
                edge = edges[edge_key(resistor, book)]
                resistance = {
                    "book": resistor,
                    "label": label(resistor),
                    "relation": edge["relation"],
                    "fault_line": edge["fault_line"],
                    "scene": edge["scene"],
                }
                fault_line = edge["fault_line"]
                scene_beat = edge["scene"]
            else:
                resistance = None
                fault_line = "No prior jurisdiction; this is the first assertion."
                scene_beat = profile["scene"]

            covers.append(
                {
                    "source": before["id"],
                    "target": after["id"],
                    "added": book,
                    "added_label": label(book),
                    "direction": "assertion",
                    "reverse_direction": "subtraction",
                    "jurisdiction_before": before["jurisdiction"],
                    "jurisdiction_after": after["jurisdiction"],
                    "rank_before": before["rank"],
                    "rank_after": after["rank"],
                    "argument_load_before": before["argument_load"],
                    "argument_load_after": after["argument_load"],
                    "assertion": f"{label(book)} enters. {profile['entering']}",
                    "subtraction": f"{label(book)} leaves. {profile['leaving']}",
                    "resisted_by": resistance,
                    "fault_line": fault_line,
                    "scene_beat": scene_beat,
                    "reverse_cost": profile["price"],
                    "meaning": (
                        f"Assertion: {label(book)} enters {before['jurisdiction']}. "
                        f"Reverse: {label(book)} leaves {after['jurisdiction']}. "
                        f"Price of the reverse move: {profile['price']}."
                    ),
                }
            )

    internal_arguments = sum(subset["argument_load"] for subset in subsets)
    ordered_selections = sum(
        math.perm(len(ids), size) for size in range(len(ids) + 1)
    )
    payload = {
        "title": "RToC Book Combinatorics",
        "principle": (
            "A pair is an argument. A subset is a jurisdiction. A cover is an "
            "event. Every node and edge carries story consequences."
        ),
        "semantics": {
            "rank_names": RANK_NAMES,
            "argument_load": (
                "Each subset carries every pairwise argument among its books. "
                "C(k,2) arguments must be held at once."
            ),
            "focus_rule": (
                "A scene containing Tao is read through a Tao edge; otherwise "
                "the earliest canonical pair governs."
            ),
            "cover_rule": (
                "Ascending a cover is an assertion by the entering book; "
                "descending the same cover is a subtraction and costs the "
                "subtracting book a piece of itself."
            ),
            "reading_order": (
                "An order is a path of upward covers. The first book makes the "
                "first assertion; each later book enters a jurisdiction already "
                "shaped by the books before it. The same set of books in a "
                "different order has a different first argument, so 8! orders "
                "are not interchangeable."
            ),
            "resistance_rule": (
                "The entering book is resisted by Tao if Tao is already in the "
                "jurisdiction. If Tao is the book entering, Tripitaka resists "
                "first when present, then Bible, Quran, Gita, Avesta, Edda, and "
                "Popol Vuh. Otherwise the earliest book resists."
            ),
        },
        "base_books": base_books,
        "counts": {
            "base_books": len(ids),
            "all_subsets": 2 ** len(ids),
            "nonempty_subsets": 2 ** len(ids) - 1,
            "empty_set": 1,
            "by_size": {
                str(size): math.comb(len(ids), size)
                for size in range(len(ids) + 1)
            },
            "cover_relations": len(covers),
            "internal_argument_instances": internal_arguments,
            "ordered_selections_including_empty": ordered_selections,
            "ordered_selections_nonempty": ordered_selections - 1,
            "full_orderings": math.factorial(len(ids)),
        },
        "subsets": subsets,
        "covers": covers,
    }

    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT}")
    print(f"subsets: {len(subsets)}")
    print(f"covers: {len(covers)}")
    print(f"internal argument instances: {internal_arguments}")
    print(f"by size: {payload['counts']['by_size']}")


if __name__ == "__main__":
    main()
