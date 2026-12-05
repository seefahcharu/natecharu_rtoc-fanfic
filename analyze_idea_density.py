#!/usr/bin/env python3
"""Sample chapters for idea density and latent combinatorial load.

This is a deterministic, local-first heuristic. It is not a literary quality
oracle. It answers a narrower question:

    How much of the book's conceptual graph is active in this chapter, and how
    much of it is latent in the jurisdiction the chapter occupies?

Surface signals come from the book lexicons: carriers, canonical terms, and
distinctive concepts. Latent signals come from the semantic lattice: the
chapter's detected book subset gives it C(k,2) internal arguments and 8-k
adjacent covers.

Outputs:
  idea-density.json
  idea-density.md
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRAPH = ROOT / "book-graph.json"
COMBINATORICS = ROOT / "book-combinatorics.json"
OUT_JSON = ROOT / "idea-density.json"
OUT_MD = ROOT / "idea-density.md"

# Strong terms identify a book by name, carrier, or a concept that is close to
# unique to it. Weak terms are shared or ambient and only count toward presence
# when they accumulate.
BOOK_LEXICON = {
    "bible": {
        "strong": [
            "bible",
            "seo-ah",
            "seo ah",
            "psalm",
            "exodus",
            "corinthians",
            "1 kings",
            "gospel",
            "resurrection",
            "forgiveness",
            "hospice",
            "jesus",
            "christ",
        ],
        "weak": [
            "god",
            "lord",
            "grace",
            "forgive",
            "pray",
            "prayer",
            "angel",
            "sin",
            "mercy",
            "word",
        ],
    },
    "quran": {
        "strong": [
            "quran",
            "qur'an",
            "allah",
            "yusuf",
            "recitation",
            "tawhid",
            "surah",
            "mosque",
            "islam",
            "muslim",
            "iconoclast",
        ],
        "weak": [
            "recite",
            "submission",
            "submit",
            "idol",
            "judgment",
            "one god",
            "mercy",
        ],
    },
    "tripitaka": {
        "strong": [
            "tripitaka",
            "buddha",
            "buddhist",
            "sutra",
            "beop-jin",
            "beop jin",
            "anatta",
            "heart sutra",
            "kalama",
            "dependent origination",
            "nirvana",
            "abbot",
        ],
        "weak": [
            "emptiness",
            "empty",
            "no-self",
            "dharma",
            "monk",
            "bowl",
            "compassion",
            "self",
            "suffering",
        ],
    },
    "gita": {
        "strong": [
            "gita",
            "bhagavad",
            "krishna",
            "arjuna",
            "priya",
            "chariot",
            "fruits of action",
            "field of action",
        ],
        "weak": [
            "duty",
            "field",
            "devotion",
            "warrior",
            "karma",
            "action",
            "fruits",
        ],
    },
    "avesta": {
        "strong": [
            "avesta",
            "zoroaster",
            "zarathustra",
            "farah",
            "ashem",
            "ahura",
            "mazda",
            "fire temple",
            "truth-teller",
            "firekeeper",
        ],
        "weak": [
            "fire",
            "truth",
            "lie",
            "purity",
            "purify",
            "flame",
            "burn",
        ],
    },
    "edda": {
        "strong": [
            "edda",
            "odin",
            "thor",
            "ragnar",
            "ragnarok",
            "havamal",
            "valhalla",
            "norse",
            "rune-carver",
        ],
        "weak": [
            "rune",
            "doom",
            "fate",
            "kinsmen",
            "sacrifice",
            "glory",
        ],
    },
    "popol": {
        "strong": [
            "popol",
            "vuh",
            "mina",
            "ixchel",
            "maize",
            "quiche",
            "quiché",
            "xibalba",
            "storyteller",
            "retelling",
        ],
        "weak": [
            "twins",
            "underworld",
            "story",
            "retell",
            "creation",
            "character",
        ],
    },
    "tao": {
        "strong": [
            "tao",
            "tao te ching",
            "laozi",
            "lao tzu",
            "han yul",
            "subtraction",
            "nameless",
            "unnamed",
            "wu wei",
            "non-action",
            "translator",
            "translation",
        ],
        "weak": [
            "subtract",
            "margin",
            "vessel",
            "the way",
            "name",
            "nothing",
            "guest",
        ],
    },
}

CARRIER_ALIASES = {
    "bible": ["baek seo-ah", "seo-ah"],
    "quran": ["yusuf kim", "yusuf"],
    "tripitaka": ["ven. beop-jin", "beop-jin"],
    "gita": ["priya seo", "priya"],
    "avesta": ["farah mun", "farah"],
    "edda": ["ragnar han", "ragnar"],
    "popol": ["mina ixchel", "mina"],
    "tao": ["han yul"],
}

STOPWORDS = {
    "the", "and", "that", "this", "with", "from", "have", "has", "had", "was",
    "were", "are", "is", "be", "been", "being", "not", "but", "for", "you",
    "your", "his", "her", "its", "their", "our", "they", "them", "there",
    "what", "when", "where", "who", "whom", "which", "why", "how", "all",
    "any", "one", "two", "into", "onto", "over", "under", "again", "then",
    "than", "too", "very", "just", "now", "here", "out", "off", "down",
    "would", "could", "should", "will", "shall", "may", "might", "must",
    "can", "did", "does", "do", "done", "said", "says", "like", "about",
    "after", "before", "because", "while", "through", "against", "between",
    "him", "she", "it", "we", "me", "my", "mine", "us", "as", "at", "by",
    "in", "of", "on", "or", "so", "to", "up", "if", "no", "yes", "a", "an",
    "i", "he", "his", "her", "hers", "they", "theirs", "them", "this", "that",
    "these", "those", "am", "were", "been", "being", "would", "could", "should",
}


def count_term(text: str, term: str) -> int:
    """Count a term with word boundaries for single words."""
    escaped = re.escape(term)
    if re.fullmatch(r"[a-z']+", term):
        pattern = rf"\b{escaped}\b"
    else:
        pattern = escaped
    return len(re.findall(pattern, text))


def book_scores(text: str, order: list[str]) -> dict[str, dict[str, object]]:
    text = text.lower()
    scores = {}
    for book_id in order:
        profile = BOOK_LEXICON[book_id]
        strong_hits = {}
        weak_hits = {}
        for term in profile["strong"]:
            hits = count_term(text, term)
            if hits:
                strong_hits[term] = hits
        for term in profile["weak"]:
            hits = count_term(text, term)
            if hits:
                weak_hits[term] = hits
        carrier_terms = {
            alias: hits
            for alias in CARRIER_ALIASES[book_id]
            if (hits := count_term(text, alias))
        }
        carrier_hits = sum(carrier_terms.values())
        strong_total = sum(strong_hits.values())
        weak_total = sum(weak_hits.values())
        score = 2 * strong_total + weak_total
        # A carrier on the page means the book is active. Without a carrier,
        # a book must accumulate several distinctive terms; a single mention in
        # a list of the seven is an index reference, not an active jurisdiction.
        active = carrier_hits > 0 or (strong_total >= 6 and len(strong_hits) >= 3)
        mentioned = carrier_hits > 0 or strong_total > 0 or weak_total > 0
        scores[book_id] = {
            "active": active,
            "mentioned": mentioned,
            "present": active,
            "carrier_hits": carrier_hits,
            "carrier_terms": carrier_terms,
            "score": score,
            "strong_hits": strong_hits,
            "weak_hits": weak_hits,
            "unique_terms": sorted(set(strong_hits) | set(weak_hits)),
        }
    return scores


def parse_anchors(text: str) -> list[str]:
    anchors = []
    for match in re.finditer(r"^\s*>\s*—\s*(.+?)\s*$", text, flags=re.MULTILINE):
        source = match.group(1).strip()
        if source not in anchors:
            anchors.append(source)
    return anchors


def content_words(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-zÀ-ÿ']+", text.lower())
    return [
        token.strip("'")
        for token in tokens
        if len(token) > 2 and token not in STOPWORDS
    ]


def sentences(text: str) -> list[str]:
    chunks = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text).strip())
    return [chunk.strip() for chunk in chunks if len(chunk.split()) >= 8]


def score_sentence(sentence: str, order: list[str]) -> int:
    lower = sentence.lower()
    score = 0
    for book_id in order:
        profile = BOOK_LEXICON[book_id]
        for alias in CARRIER_ALIASES[book_id]:
            if count_term(lower, alias):
                score += 4
        for term in profile["strong"]:
            if count_term(lower, term):
                score += 3
        for term in profile["weak"]:
            if count_term(lower, term):
                score += 1
    score += 2 * len(re.findall(r"\b(subtract\w*|remov\w*|eras\w*|unname\w*|blank|margin)\b", lower))
    score += 2 * len(re.findall(r"\?", sentence))
    return score


def prose_only(text: str) -> str:
    """Remove headings, block quotes, rules, and tables before sampling prose."""
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("#", ">", "|", "```", "---")):
            continue
        kept.append(stripped)
    return " ".join(kept)


def sample_sentence(text: str, order: list[str]) -> str:
    candidates = sentences(prose_only(text))
    if not candidates:
        return ""
    ranked = sorted(
        ((score_sentence(sentence, order), index, sentence) for index, sentence in enumerate(candidates)),
        key=lambda item: (-item[0], item[1]),
    )
    best = ranked[0][2]
    if len(best) > 260:
        best = best[:257].rstrip() + "..."
    return best


def chapter_title(path: Path, text: str) -> str:
    first = text.splitlines()[0].strip() if text else ""
    return first.lstrip("# ").strip() or path.stem


def main() -> None:
    graph = json.loads(GRAPH.read_text())
    combinatorics = json.loads(COMBINATORICS.read_text())
    ids = [node["id"] for node in graph["nodes"]]
    order = {book_id: index for index, book_id in enumerate(ids)}
    labels = {node["id"]: node["book"] for node in graph["nodes"]}
    subsets = {subset["id"]: subset for subset in combinatorics["subsets"]}

    chapter_paths = [
        path
        for path in sorted(ROOT.glob("*.md"))
        if re.match(r"^\d{2}-", path.name) and not path.name.startswith("00-")
    ]

    chapters = []
    for path in chapter_paths:
        text = path.read_text()
        scores = book_scores(text, ids)
        active = [book_id for book_id in ids if scores[book_id]["active"]]
        mentioned = [book_id for book_id in ids if scores[book_id]["mentioned"]]
        active_subset_id = "empty" if not active else "+".join(
            sorted(active, key=order.__getitem__)
        )
        mentioned_subset_id = "empty" if not mentioned else "+".join(
            sorted(mentioned, key=order.__getitem__)
        )
        active_subset = subsets.get(active_subset_id)
        mentioned_subset = subsets.get(mentioned_subset_id)
        if active_subset is None or mentioned_subset is None:
            raise SystemExit(
                f"no lattice node for detected subset: {active_subset_id} / {mentioned_subset_id}"
            )

        words = content_words(text)
        word_count = len(text.split())
        unique_content = len(set(words))
        anchors = parse_anchors(text)
        concepts = sorted(
            {
                term
                for book_id in mentioned
                for term in scores[book_id]["unique_terms"]
            }
        )
        subtraction_hits = len(
            re.findall(
                r"\b(subtract\w*|remov\w*|eras\w*|unname\w*|blank|margin|"
                r"lose|lost|losing|cost|price|erase|erased)\b",
                text.lower(),
            )
        )
        questions = text.count("?")
        active_arguments = active_subset["argument_load"]
        mentioned_arguments = mentioned_subset["argument_load"]
        dormant_arguments = max(0, mentioned_arguments - active_arguments)
        outgoing_covers = 8 - active_subset["rank"]
        hidden_load = (
            mentioned_arguments + outgoing_covers + len(concepts) + 2 * len(anchors)
        )
        hidden_density = hidden_load / max(1, word_count) * 1000
        surface_density = len(concepts) / max(1, word_count) * 1000

        # A transparent heuristic, not an objective literary score.
        active_coverage = active_subset["rank"] / 8
        argument_coverage = active_arguments / 28
        mention_coverage = mentioned_subset["rank"] / 8
        anchor_quality = min(len(anchors) / 4, 1)
        concept_quality = min(surface_density / 25, 1)
        subtraction_quality = min(
            subtraction_hits / max(1, word_count / 1000) / 12, 1
        )
        idea_score = round(
            100
            * (
                0.20 * active_coverage
                + 0.20 * argument_coverage
                + 0.10 * mention_coverage
                + 0.15 * anchor_quality
                + 0.20 * concept_quality
                + 0.15 * subtraction_quality
            ),
            2,
        )

        chapters.append(
            {
                "file": path.name,
                "title": chapter_title(path, text),
                "words": word_count,
                "content_words": len(words),
                "unique_content_words": unique_content,
                "lexical_diversity": round(unique_content / max(1, len(words)), 3),
                "books": active,
                "book_labels": [labels[book_id] for book_id in active],
                "mentioned_books": mentioned,
                "mentioned_book_labels": [labels[book_id] for book_id in mentioned],
                "book_scores": {
                    book_id: {
                        "score": scores[book_id]["score"],
                        "active": scores[book_id]["active"],
                        "mentioned": scores[book_id]["mentioned"],
                        "carrier_hits": scores[book_id]["carrier_hits"],
                        "carrier_terms": scores[book_id]["carrier_terms"],
                        "terms": scores[book_id]["unique_terms"],
                    }
                    for book_id in ids
                },
                "subset_id": active_subset_id,
                "active_subset_id": active_subset_id,
                "jurisdiction": active_subset["jurisdiction"],
                "rank": active_subset["rank"],
                "active_rank": active_subset["rank"],
                "mentioned_subset_id": mentioned_subset_id,
                "mentioned_jurisdiction": mentioned_subset["jurisdiction"],
                "mentioned_rank": mentioned_subset["rank"],
                "state": active_subset["state"],
                "governing_question": active_subset["governing_question"],
                "latent_arguments": active_arguments,
                "active_arguments": active_arguments,
                "mentioned_arguments": mentioned_arguments,
                "dormant_arguments": dormant_arguments,
                "outgoing_covers": outgoing_covers,
                "anchors": anchors,
                "anchor_count": len(anchors),
                "concepts": concepts,
                "concept_count": len(concepts),
                "surface_density_per_1000": round(surface_density, 2),
                "hidden_load": hidden_load,
                "hidden_density_per_1000": round(hidden_density, 2),
                "subtraction_hits": subtraction_hits,
                "questions": questions,
                "idea_score": idea_score,
                "sample": sample_sentence(text, ids),
            }
        )

    chapters.sort(
        key=lambda chapter: (
            -chapter["idea_score"],
            -chapter["hidden_density_per_1000"],
            chapter["file"],
        )
    )
    payload = {
        "title": "RToC Idea Density Sample",
        "method": (
            "Deterministic local heuristic. Active books are detected from "
            "carrier presence or a cluster of distinctive terms; mentioned books "
            "also include index references. The active subset gives C(k,2) "
            "active arguments and 8-k adjacent covers. Dormant arguments are "
            "mentioned arguments minus active arguments. Hidden load = mentioned "
            "arguments + outgoing covers + unique concepts + 2*anchors. Idea "
            "score weights active book coverage 20, active argument coverage 20, "
            "mention coverage 10, anchor quality 15, concept density 20, and "
            "subtraction density 15."
        ),
        "chapters": chapters,
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    lines = [
        "# Idea Density Sample",
        "",
        "> A deterministic local heuristic, not an objective literary score.",
        "",
        "It measures how much of the book's conceptual graph is active in each chapter, and how much is latent in the jurisdiction the chapter occupies.",
        "",
        "## Ranking by idea score",
        "",
        "| Rank | Chapter | Words | Active books | Mentioned books | Active args | Dormant args | Covers out | Anchors | Concepts / 1k | Hidden load / 1k | Idea score |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for index, chapter in enumerate(chapters, 1):
        lines.append(
            "| {rank} | {title} | {words} | {active} | {mentioned} | {args} | {dormant} | {covers} | {anchors} | {concepts} | {hidden} | {score} |".format(
                rank=index,
                title=chapter["title"],
                words=chapter["words"],
                active=chapter["active_rank"],
                mentioned=chapter["mentioned_rank"],
                args=chapter["active_arguments"],
                dormant=chapter["dormant_arguments"],
                covers=chapter["outgoing_covers"],
                anchors=chapter["anchor_count"],
                concepts=chapter["surface_density_per_1000"],
                hidden=chapter["hidden_density_per_1000"],
                score=chapter["idea_score"],
            )
        )

    lines.extend(
        [
            "",
            "## What the numbers mean",
            "",
            "- **Active books** are books whose carrier is on the page, or whose distinctive terms cluster strongly enough to drive the scene.",
            "- **Mentioned books** include index references: a book named in a list is mentioned but not active.",
            "- **Active args** is `C(k,2)` for the active subset: the arguments the chapter actually has to hold.",
            "- **Dormant args** are arguments implied by mentions but not activated by a carrier or scene.",
            "- **Covers out** is `8-k`: the one-book exits still available from the active jurisdiction.",
            "- **Hidden load** counts mentioned arguments, adjacent covers, unique concepts, and canonical anchors.",
            "- **Idea score** is a weighted heuristic: active books 20, active arguments 20, mention coverage 10, anchors 15, concept density 20, subtraction density 15.",
            "",
            "## Chapter samples",
            "",
        ]
    )
    for chapter in chapters:
        lines.extend(
            [
                f"### {chapter['title']}",
                "",
                f"- File: `{chapter['file']}`",
                f"- Active jurisdiction: **{chapter['jurisdiction']}**",
                f"- Mentioned jurisdiction: {chapter['mentioned_jurisdiction']}",
                f"- State: {chapter['state']}",
                f"- Governing question: {chapter['governing_question']}",
                f"- Active books: {', '.join(chapter['book_labels']) or 'none'}",
                f"- Mentioned books: {', '.join(chapter['mentioned_book_labels']) or 'none'}",
                f"- Active pairwise arguments: {chapter['active_arguments']}",
                f"- Dormant arguments: {chapter['dormant_arguments']}",
                f"- Adjacent covers: {chapter['outgoing_covers']}",
                f"- Anchors: {chapter['anchor_count']}",
                f"- Densest sample: “{chapter['sample']}”",
                "",
            ]
        )

    OUT_MD.write_text("\n".join(lines) + "\n")

    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")
    for chapter in chapters:
        print(
            f"{chapter['title']}: {chapter['active_rank']} active / "
            f"{chapter['mentioned_rank']} mentioned, "
            f"{chapter['active_arguments']} active args, "
            f"{chapter['dormant_arguments']} dormant, "
            f"{chapter['hidden_density_per_1000']} hidden/1k, "
            f"score {chapter['idea_score']}"
        )


if __name__ == "__main__":
    main()
