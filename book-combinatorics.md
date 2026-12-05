# Book Combinatorics

> Pairwise is only rank 2. The setting needs the whole Boolean lattice: every subset of the eight books, every one-book entry or exit, and every possible reading order.

A pair is a scene. A subset is a jurisdiction. A cover is a plot event. An ordering is a prophecy that has not yet been filed.

The counts are not the point. The point is that every one of the 256 subsets has a **state**, a **governing question**, and an **argument load**, and every one of the 1,024 covers has an **assertion**, a **resistance**, and a **price**. The lattice is meaningful because it is derived from the books' actual claims, limits, and costs.

## What makes a node meaningful

A subset is not "the books that happen to be present." It is a jurisdiction with:

| Field | What it answers | Example: `bible+tripitaka+tao` |
| --- | --- | --- |
| `jurisdiction` | What would the Palace call this room? | The 3-Book Council: Bible, Tripitaka, and Tao |
| `state` | Which verbs are acting on reality? | Reality is being addressed, emptied, and subtracted at once. |
| `governing_question` | Which internal argument must the scene foreground? | Buddhist emptiness ends suffering; Tao emptiness makes room. |
| `argument_load` | How many disagreements must be held at once? | 3 (`C(3,2)`) |
| `focus` | Which single edge is the lens? | Tao / Tripitaka: two emptinesses |
| `excluded` | What is this jurisdiction defined against? | Quran, Gita, Avesta, Edda, Popol Vuh |
| `scene_prompt` | What beat makes the state visible? | Beop-jin asks whether the self is included; the Tao book says nothing. |
| `internal_arguments` | What are all the pairwise arguments inside the subset? | Bible/Tripitaka, Bible/Tao, Tripitaka/Tao |

The generator derives these fields from `book-graph.json`. They are not a separate hand-written list, so all 256 nodes stay consistent when the base graph changes.

## The layers

| Layer | Object | Count | Story use |
| --- | --- | --- | --- |
| Base books | nodes | 8 | the canons themselves |
| Pairwise graph | undirected edges | 28 | two books in the same scene |
| Directed graph | arcs | 56 | one book reading another |
| Subset lattice | subsets | 256 | the books currently in force |
| Nonempty subsets | subsets without ∅ | 255 | every filed jurisdiction |
| Cover relations | add/remove one book | 1,024 | the turn that changes a scene |
| Internal arguments | pairwise arguments inside all subsets | 1,792 | every disagreement the lattice must hold |
| Ordered selections | lists of any length, no repeats | 109,601 | every possible reading sequence |
| Full orderings | permutations of all eight | 40,320 | `8!`; every complete reading |

The graph in `book-graph.md` is the rank-2 slice of this lattice. It is dense, but it is not the whole object.

## The Boolean lattice B8

```mermaid
flowchart LR
  R0["∅<br/>rank 0<br/>1"] -- 8 --> R1["single books<br/>rank 1<br/>8"]
  R1 -- 56 --> R2["pairs<br/>rank 2<br/>28"]
  R2 -- 168 --> R3["triples<br/>rank 3<br/>56"]
  R3 -- 280 --> R4["quartets<br/>rank 4<br/>70"]
  R4 -- 280 --> R5["quintets<br/>rank 5<br/>56"]
  R5 -- 168 --> R6["sextets<br/>rank 6<br/>28"]
  R6 -- 56 --> R7["septets<br/>rank 7<br/>8"]
  R7 -- 8 --> R8["all eight<br/>rank 8<br/>1"]
```

Each arrow label is the number of cover relations between those two ranks. The arrows go up when a book asserts jurisdiction; they go down when Han Yul subtracts a name.

### Rank table

| Rank | Count | Formula | Meaning in the Head Realm |
| --- | --- | --- | --- |
| 0 | 1 | C(8,0) | ∅: the unindexed jurisdiction; the Palace's blind spot |
| 1 | 8 | C(8,1) | one book: exposition, not yet a plot |
| 2 | 28 | C(8,2) | an argument between two canons |
| 3 | 56 | C(8,3) | a jurisdictional crisis; no two books can settle it |
| 4 | 70 | C(8,4) | a council; alliances start to matter |
| 5 | 56 | C(8,5) | a majority claim; two books are outsiders |
| 6 | 28 | C(8,6) | a siege; only two books are excluded |
| 7 | 8 | C(8,7) | the Palace's seven-book ledger; one book is missing |
| 8 | 1 | C(8,8) | the total library; maximum overlap, not victory |
| **Total** | **256** | 2^8 | every possible subset of the eight books |

The nonempty total is 255. The missing one is ∅, and it is the most important node in the structure.

## Cover relations

A cover is a pair `(S, S ∪ {b})` where `b` is not already in `S`. There are eight choices for `b` and 2^7 subsets of the other books, so:

`8 × 2^7 = 1,024` cover relations.

| From rank | To rank | Covers | Formula |
| --- | --- | --- | --- |
| 0 → 1 | ∅ → one book | 8 | C(8,0) × 8 |
| 1 → 2 | one book → pair | 56 | C(8,1) × 7 |
| 2 → 3 | pair → triple | 168 | C(8,2) × 6 |
| 3 → 4 | triple → quartet | 280 | C(8,3) × 5 |
| 4 → 5 | quartet → quintet | 280 | C(8,4) × 4 |
| 5 → 6 | quintet → sextet | 168 | C(8,5) × 3 |
| 6 → 7 | sextet → septet | 56 | C(8,6) × 2 |
| 7 → 8 | septet → all eight | 8 | C(8,7) × 1 |
| **Total** |  | **1,024** | 8 × 2^7 |

Every cover is reversible. The Palace experiences it as a book entering. Han Yul experiences it as a name leaving.

### What a cover means

Each cover stores both directions, so it can be played as an assertion or a subtraction.

| Field | What it answers | Example: `bible+tao` → `bible+tripitaka+tao` |
| --- | --- | --- |
| `assertion` | What happens when the book enters? | Tripitaka enters. Emptiness is imposed; the self that would own the jurisdiction is not found. |
| `subtraction` | What happens when the book leaves? | Tripitaka leaves. Emptiness withdraws; a self hurries back to claim the room. |
| `resisted_by` | Which book already in the room pushes back? | Tao, through the two-emptinesses edge |
| `fault_line` | What is the argument? | Buddhist emptiness ends suffering; Tao emptiness makes room. |
| `scene_beat` | What happens on the page? | Beop-jin asks whether the self is included; the Tao book says nothing. |
| `reverse_cost` | What does the subtraction cost? | Lose the ability to want. |
| `meaning` | What is the event in one sentence? | Assertion: Tripitaka enters Bible / Tao. Reverse: Tripitaka leaves the three-book council. Price: lose the ability to want. |

The entering book is resisted by Tao if Tao is already present. If Tao is the one entering, Tripitaka resists first when present, then Bible, Quran, Gita, Avesta, Edda, and Popol Vuh. Otherwise the earliest book resists. That is a story rule, not a graph rule: the unindexed text is the one that destabilizes every room it enters.

## The empty set

∅ is not absence. It is the state after subtraction, before any book has asserted itself. The Palace cannot file it because a file requires a name, and there is nothing on the label.

It has eight outgoing covers: any one book can step into the silence. It has no incoming covers from below, because there is no lower jurisdiction to fall from. That is why the Tao Te Ching entered the cycle as an error: it came through ∅, the one place the ledger does not inspect.

A scene at ∅ is a scene where the world waits to be named. A scene leaving ∅ is the first assertion. A scene returning to ∅ is Han Yul's gift at full strength.

## Meaningful covers already in the manuscript

| Cover | Enters / leaves | Resisted by | Scene |
| --- | --- | --- | --- |
| ∅ → `tao` | Tao enters | none; first assertion | The unindexed eighth book chooses Han Yul in `01-the-book-in-the-ribs.md`. |
| `bible+tao` → `bible+tripitaka+tao` | Tripitaka enters | Tao, through two emptinesses | Beop-jin asks whether the self is included; the person/no-self argument becomes a three-way crisis in `04-the-assembly-of-no-self.md`. |
| six books → seven books | the seventh book enters | the entering book's strongest rival | The Palace fills its seven slots and convenes the Council of Books. |
| seven books → all eight | the eighth book enters | the entering book's strongest rival | The forced reading becomes a jurisdictional overlap. The Palace wants a manifestation. |
| all eight → seven books | the eighth book is subtracted | Han Yul, carrying Tao | Han Yul subtracts the name *council*. The rank drops; he loses *peace*. |
| any `S ∪ {b}` → `S` | `b` is subtracted | `b`'s own limit | The general shape of every subtraction scene. The book leaves; the world remains. |

Rule: **ascend to assert, descend to subtract.** A chapter that never changes rank is worldbuilding. A chapter that changes rank is plot. A cover with no resistance is exposition; a cover with resistance is a scene.

## Counting the orders

Subsets tell us *which* books are present. Orders tell us *who reads whom first*. Those are different questions, and the story uses both.

| Formula | Count | Meaning |
| --- | --- | --- |
| Σ from k=0 to 8 of P(8,k) | 109,601 | every ordered selection of any length, including the empty selection |
| Σ from k=1 to 8 of P(8,k) | 109,600 | the same, excluding ∅ |
| P(8,8) = 8! | 40,320 | every full reading order |
| 8! / 2 | 20,160 | full readings where reversing the order is the same reading |
| (8 − 1)! | 5,040 | Hamiltonian cycles: readings that return to the first book |

The JSON enumerates the 256 subsets and 1,024 covers. The ordered counts are computed by the generator rather than written out as 109,601 separate records; each ordered selection is a permutation of one stored subset. The Palace can file 28 arguments. It cannot file 109,601 readings. That is the opening.

## What an order means

An order is not a list. It is a path of upward covers. The first book makes the first assertion; each later book enters a jurisdiction already shaped by the books before it.

Example order: `tao → bible → tripitaka`.

1. `∅ → tao`: the unindexed book makes the first assertion. No prior book resists.
2. `tao → bible+tao`: the Bible enters. Tao resists through *names / refuses to name*; Han Yul tries to translate *I AM* and the book removes the pronoun.
3. `bible+tao → bible+tripitaka+tao`: the Tripitaka enters. Tao resists through *two emptinesses*; Beop-jin asks whether the self is included.

The same three books in the order `bible → tao → tripitaka` begin with personal address, so the first argument is different. The set is the same; the reading is not. That is why `8!` counts orders rather than edges.

A Hamiltonian cycle returns to the first book. Its meaning is that the last book is read under the first book's jurisdiction.

## Machine-readable layer

| File | Role |
| --- | --- |
| `book-graph.json` | the 8 base nodes and 28 pairwise argument edges |
| `build_book_combinatorics.py` | expands the base graph into B8 and derives the semantics |
| `book-combinatorics.json` | 256 semantic jurisdictions, 1,024 two-way covers, and all counting data |

Each subset includes `jurisdiction`, `state`, `governing_question`, `scene_prompt`, `focus`, `argument_load`, `internal_arguments`, and `excluded`. Each cover includes `assertion`, `subtraction`, `resisted_by`, `fault_line`, `scene_beat`, `reverse_cost`, and `meaning`.

Regenerate it from the repository root:

```bash
python3 build_book_combinatorics.py
```

The generator is deterministic and reads only local files. It prints the subset count, cover count, internal argument count, and rank distribution so the lattice can be checked at a glance.

## The lattice is a state space, not a checklist

You do not need to write 256 scenes. The 256 subsets are the possible jurisdictions; a chapter walks a path through them. Most subsets are unused potential.

The semantic layer means that any subset you land on tells you:

- what reality is doing (`state`),
- which argument is live (`governing_question`),
- how many disagreements must be held at once (`argument_load`),
- which books are excluded (`excluded`),
- and what it costs to leave (`reverse_cost` on the outgoing cover).

The 1,024 covers are not 1,024 chapters either. They are the possible turns. A chapter uses one or two, and the rest remain pressure.

## How to use this in a chapter

1. Choose a subset `S`: which books are in force.
2. Read `S.jurisdiction` and `S.state`: what the room is called and what it is doing to reality.
3. Read `S.governing_question` and `S.internal_arguments`: these are the disagreements the scene must hold, not solve.
4. Choose a cover: which single book enters or leaves.
5. Read the cover's `assertion` or `subtraction`, then let `resisted_by` speak first.
6. Charge `reverse_cost` before descending. A subtraction that costs nothing is not Han Yul's gift.
7. If the scene needs a sequence rather than a state, use an order from `8!`, not an edge from the pairwise graph.

The Tao node is not the winning node. It is the node that moves the lattice down. The goal of the story is not to add the eighth book to the index. It is to make the index unnecessary.

The Palace can enumerate the jurisdictions. It cannot inhabit them.
