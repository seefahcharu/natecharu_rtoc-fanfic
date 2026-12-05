# The Book Graph

> The books are not a shelf. They are a graph. Every book is a node; every pair is an edge; every edge is an argument.

## Nodes

| Node | Book | Carrier | Faction | Domain | Claim | Limit | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bible` | The Bible | Baek Seo-ah | The Open Door | personal address, grace, resurrection, the Word | God speaks; the Word becomes flesh | cannot be wielded; it answers love | forgive the unforgivable, or the book closes |
| `quran` | The Quran | Yusuf Kim | The House of One | recitation, tawhid, mercy, judgment | God is One; recitation collapses multiplicity | must be recited, not used | submit, not command |
| `tripitaka` | The Tripitaka | Ven. Beop-jin | The Silent Order | no-self, dependent origination, compassion | form is emptiness; the self is optional | cannot save someone who clings | lose the ability to want |
| `gita` | The Bhagavad Gita | Priya Seo | The Field | duty, devotion, the field of action | act without attachment to the fruits of action | only works where there is a duty | act even when action is wrong |
| `avesta` | The Avesta | Farah Mun | The Pure | truth, fire, the cosmic choice | truth is best; fire separates truth from lie | cannot forgive; it can only purify | choose absolutely |
| `edda` | The Poetic Edda | Ragnar Han | The Fated | fate, runes, sacrifice, doom | the doom is real; glory is what survives | cannot avert Ragnarok | every rune costs a real sacrifice |
| `popol` | The Popol Vuh | Mina Ixchel | The Storytellers | creation, twins, the underworld, maize | the world is a story that can be retold | needs a story; silence breaks it | become a character in someone else's story |
| `tao` | The Tao Te Ching | Han Yul | The Guests | namelessness, non-action, yielding, subtraction | the name that can be named is not the constant name | cannot subtract what he loves | every subtraction removes a word from his identity |

## The dense graph

The diagram is deliberately unlabeled. Labels would make it look like a hierarchy. It is not a hierarchy. It is a hairball, and the hairball is the setting.

```mermaid
flowchart LR
  bible(["Bible<br/>Seo-ah"])
  quran(["Quran<br/>Yusuf"])
  tripitaka(["Tripitaka<br/>Beop-jin"])
  gita(["Gita<br/>Priya"])
  avesta(["Avesta<br/>Farah"])
  edda(["Edda<br/>Ragnar"])
  popol(["Popol Vuh<br/>Mina"])
  tao(["Tao Te Ching<br/>Han Yul"])

  bible --- quran
  bible --- tripitaka
  bible --- gita
  bible --- avesta
  bible --- edda
  bible --- popol
  bible --- tao

  quran --- tripitaka
  quran --- gita
  quran --- avesta
  quran --- edda
  quran --- popol
  quran --- tao

  tripitaka --- gita
  tripitaka --- avesta
  tripitaka --- edda
  tripitaka --- popol
  tripitaka --- tao

  gita --- avesta
  gita --- edda
  gita --- popol
  gita --- tao

  avesta --- edda
  avesta --- popol
  avesta --- tao

  edda --- popol
  edda --- tao

  popol --- tao

  classDef book fill:#f7f7f7,stroke:#333,stroke-width:1px;
  classDef eighth fill:#ffffff,stroke:#000000,stroke-width:2px,stroke-dasharray: 5 5;
  class bible,quran,tripitaka,gita,avesta,edda,popol book;
  class tao eighth;
```

## Density check

| Nodes | Possible edges | Present edges | Density | Degree of each node |
| --- | --- | --- | --- | --- |
| 8 | 28 | 28 | 1.0 | 7 |

The graph is complete. The story is not.

## Counting the graph

The graph has two densities.

| Layer | Formula | Count | What it counts |
| --- | --- | --- | --- |
| Nodes | 8 | 8 | books |
| Undirected argument edges | C(8,2) = 8 × 7 / 2 | 28 | every pair of books has one argument |
| Directed readings | 8 × 7 | 56 | one book reading another |
| Ordered readings | 8! | 40,320 | every possible sequence of all eight books |
| Unordered readings | 8! / 2 | 20,160 | sequences where reverse order is the same reading |
| Hamiltonian cycles | (8 − 1)! | 5,040 | readings that return to the first book |

`8!` is not the number of edges. It is the number of ways to order the nodes. The graph is dense at the level of arguments and factorial at the level of readings. The Palace can file 28 arguments. It cannot file 40,320 readings. That is the opening.

## Beyond pairs: the full lattice

Rank 2 is not enough. The complete object is the Boolean lattice B8: every subset of the eight books, every one-book cover relation, and every possible reading order.

| Object | Formula | Count |
| --- | --- | --- |
| Book nodes | 8 | 8 |
| Pairwise argument edges | C(8,2) | 28 |
| All subsets | 2^8 | 256 |
| Nonempty subsets | 2^8 − 1 | 255 |
| Cover relations | 8 × 2^7 | 1,024 |
| Internal arguments | C(8,2) × 2^6 | 1,792 |
| Ordered selections | Σ P(8,k) | 109,601 |
| Full orderings | 8! | 40,320 |

An edge is a scene between two books. A subset is the jurisdiction currently in force. A cover is the moment one book enters or leaves. ∅ is the unindexed blind spot the Palace cannot file.

The full treatment is in `book-combinatorics.md`; the structured version is `book-combinatorics.json`, generated by `build_book_combinatorics.py`. Each subset carries a jurisdiction name, state, governing question, and internal arguments. Each cover carries an assertion, a resistance, and a price.

## The Tao and the seven

| Pair | Edge | Fault line | Scene hook |
| --- | --- | --- | --- |
| Tao ↔ Bible | names / refuses to name | Is the ultimate a Person or a way? | Han Yul tries to translate *I AM*; the book removes the pronoun. |
| Tao ↔ Quran | silence / recitation | The One commands; the Way yields. | Yusuf recites; the Tao book goes quiet but does not submit. |
| Tao ↔ Tripitaka | two emptinesses | Buddhist emptiness ends suffering; Tao emptiness makes room. | Beop-jin asks whether the self is included; the Tao book says nothing. |
| Tao ↔ Gita | non-action / action | Duty versus non-contention. | Priya draws her sword; Han Yul refuses to name it; it is still a sword. |
| Tao ↔ Avesta | both/neither / truth-lie | Inclusion versus purification. | Farah's flame bends toward Han Yul and cannot decide if he is true or false. |
| Tao ↔ Edda | no fixed fate / doom | Useless survival versus heroic death. | Ragnar offers a rune; Han Yul subtracts the name of the doom; Ragnar laughs. |
| Tao ↔ Popol Vuh | nameless origin / named origin | Refusal versus retelling. | Mina tells a story about Han Yul; the Tao book edits the margin and the story changes. |

## Among the seven

| Pair | Edge | Fault line | Scene hook |
| --- | --- | --- | --- |
| Bible ↔ Quran | Word / recitation | Incarnation versus tawhid; grace versus submission. | Seo-ah and Yusuf argue whether the voice at the grave is a person or a message. |
| Bible ↔ Tripitaka | person / no-self | Love versus detachment. | Seo-ah says, "You are not a sign; you are a person." Beop-jin says, "Let him be empty." |
| Bible ↔ Gita | grace / duty | Gift versus action. | Priya asks whether grace excuses inaction; Seo-ah asks whether duty can love an enemy. |
| Bible ↔ Avesta | forgiveness / purification | Mercy versus purity. | Farah wants to burn the fraud label; Seo-ah wants to forgive the Curator; the label does not burn. |
| Bible ↔ Edda | resurrection / doom | Hope versus fatalism. | Ragnar asks what Seo-ah's God does about Ragnarok; she says, "He ends it"; he says, "That's what I'm afraid of." |
| Bible ↔ Popol Vuh | Word / story | Revelation versus retelling. | Mina offers to tell the dead girl back to life; Seo-ah says she is not a story; Mina says everyone is. |
| Quran ↔ Tripitaka | submission / no-self | Surrender to a Person versus release from self. | Yusuf says, "There is no god but God"; Beop-jin says, "There is no self to submit"; both are silence. |
| Quran ↔ Gita | one God / many forms | Iconoclasm versus avatar. | Yusuf recites; the Gita's chariot appears; the chariot has no idol, but it is still an image. |
| Quran ↔ Avesta | mercy / judgment | Mercy versus dualism. | Farah asks if fire can burn a lie without burning the liar; Yusuf says only God judges. |
| Quran ↔ Edda | judgment / doom | Accountability versus fatalism. | Ragnar's runes predict a doom; Yusuf says a doom is not a judgment; Ragnar says it is worse. |
| Quran ↔ Popol Vuh | revelation / retelling | Fixed text versus living story. | Mina retells the Quran's story of the girl; Yusuf stops her at the first changed word. |
| Tripitaka ↔ Gita | non-action / duty | Detachment versus engagement. | Priya asks Beop-jin to fight; he says, "There is no one to fight"; she says, "That's convenient." |
| Tripitaka ↔ Avesta | compassion / purification | Acceptance versus division. | Farah's fire finds no lie in Beop-jin; he says there is no one there; she says that is a lie. |
| Tripitaka ↔ Edda | no-self / heroic name | Erasure versus legacy. | Ragnar carves Beop-jin's name; Beop-jin says it is not his; the rune still glows. |
| Tripitaka ↔ Popol Vuh | emptiness / story | Release from story versus rebirth in story. | Mina tells a story where Beop-jin is the hero; he forgets the story and the story forgets him. |
| Gita ↔ Avesta | action / purification | Ends versus means. | Priya fights a lie; Farah burns it; the battlefield becomes a fire temple. |
| Gita ↔ Edda | duty / doom | Duty versus fate. | Priya and Ragnar argue whether a doomed warrior should still fight; both say yes for different reasons. |
| Gita ↔ Popol Vuh | field / story | Agency versus script. | Priya refuses a role; Mina says the refusal is the role. |
| Avesta ↔ Edda | truth / doom | Purification versus inevitability. | Farah asks if the doom can be burned; Ragnar says no, but it can be made meaningful; she says that is a lie. |
| Avesta ↔ Popol Vuh | truth / story | Absolute truth versus narrative truth. | Farah's fire tests Mina's story; the story changes each time and the flame cannot decide. |
| Edda ↔ Popol Vuh | doom / retelling | Fate versus revision. | Ragnar carves the doom; Mina tells it again with a different ending; the rune cracks. |

## How to use the graph

1. Pick two nodes.
2. Read the edge between them.
3. Put a character from one node in a scene governed by the other.
4. Do not resolve the edge. Resolve the scene.

A scene that uses one book is exposition. A scene that uses two is plot. A scene that uses three is a jurisdictional crisis. Four or more books belong to the lattice, not the pairwise graph; see `book-combinatorics.md`.

The Tao node is not the winning node. It is the node that refuses to be a node. Its edges are refusals, not absorptions. The graph is complete because every book has something to say about every other book. It is not complete because they agree.
