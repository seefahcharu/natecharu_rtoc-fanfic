# Idea Density Sample

> A deterministic local heuristic, not an objective literary score.

It measures how much of the book's conceptual graph is active in each chapter, and how much is latent in the jurisdiction the chapter occupies.

## Ranking by idea score

| Rank | Chapter | Words | Active books | Mentioned books | Active args | Dormant args | Covers out | Anchors | Concepts / 1k | Hidden load / 1k | Idea score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Chapter Two — The Man Upstairs | 3780 | 8 | 8 | 28 | 0 | 0 | 6 | 11.9 | 22.49 | 77.83 |
| 2 | Chapter Five — The City That Was Not Named | 5285 | 8 | 8 | 28 | 0 | 0 | 2 | 9.08 | 15.14 | 69.73 |
| 3 | Chapter Four — The Assembly of No-Self | 4309 | 8 | 8 | 28 | 0 | 0 | 2 | 11.84 | 19.26 | 69.29 |
| 4 | Chapter Six — The Previous One | 3297 | 3 | 6 | 3 | 12 | 5 | 2 | 6.37 | 13.65 | 36.94 |
| 5 | Chapter Three — The Still Small Voice | 2417 | 3 | 5 | 3 | 7 | 5 | 2 | 9.1 | 16.96 | 36.36 |
| 6 | Chapter One — The Book in the Ribs | 2600 | 1 | 8 | 0 | 28 | 7 | 2 | 12.69 | 27.69 | 34.0 |

## What the numbers mean

- **Active books** are books whose carrier is on the page, or whose distinctive terms cluster strongly enough to drive the scene.
- **Mentioned books** include index references: a book named in a list is mentioned but not active.
- **Active args** is `C(k,2)` for the active subset: the arguments the chapter actually has to hold.
- **Dormant args** are arguments implied by mentions but not activated by a carrier or scene.
- **Covers out** is `8-k`: the one-book exits still available from the active jurisdiction.
- **Hidden load** counts mentioned arguments, adjacent covers, unique concepts, and canonical anchors.
- **Idea score** is a weighted heuristic: active books 20, active arguments 20, mention coverage 10, anchors 15, concept density 20, subtraction density 15.

## Chapter samples

### Chapter Two — The Man Upstairs

- File: `02-the-man-upstairs.md`
- Active jurisdiction: **The Total Library**
- Mentioned jurisdiction: The Total Library
- State: Reality is being addressed, recited, emptied, acted upon, separated, doomed, retold, and subtracted at once.
- Governing question: Buddhist emptiness ends suffering; Tao emptiness makes room.
- Active books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Mentioned books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Active pairwise arguments: 28
- Dormant arguments: 0
- Adjacent covers: 0
- Anchors: 6
- Densest sample: “I was running out of names.” In a room full of maize and dust, Mina Ixchel was grinding corn.”

### Chapter Five — The City That Was Not Named

- File: `05-the-city-that-was-not-named.md`
- Active jurisdiction: **The Total Library**
- Mentioned jurisdiction: The Total Library
- State: Reality is being addressed, recited, emptied, acted upon, separated, doomed, retold, and subtracted at once.
- Governing question: Buddhist emptiness ends suffering; Tao emptiness makes room.
- Active books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Mentioned books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Active pairwise arguments: 28
- Dormant arguments: 0
- Adjacent covers: 0
- Anchors: 2
- Densest sample: “Han Yul went in through the hospice door because he could hear Seo-ah's voice.”

### Chapter Four — The Assembly of No-Self

- File: `04-the-assembly-of-no-self.md`
- Active jurisdiction: **The Total Library**
- Mentioned jurisdiction: The Total Library
- State: Reality is being addressed, recited, emptied, acted upon, separated, doomed, retold, and subtracted at once.
- Governing question: Buddhist emptiness ends suffering; Tao emptiness makes room.
- Active books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Mentioned books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Active pairwise arguments: 28
- Dormant arguments: 0
- Adjacent covers: 0
- Anchors: 2
- Densest sample: “Mina Ixchel had a basket of maize at her feet and was shelling it with her thumbs.”

### Chapter Six — The Previous One

- File: `06-the-previous-one.md`
- Active jurisdiction: **The 3-Book Council: Bible, Edda, and Tao**
- Mentioned jurisdiction: The 6-Book Council: Bible, Tripitaka, Gita, Edda, Popol Vuh, and Tao
- State: Reality is being addressed, doomed, and subtracted at once.
- Governing question: Is the ultimate a Person or a way?
- Active books: The Bible, The Poetic Edda, The Tao Te Ching
- Mentioned books: The Bible, The Tripitaka, The Bhagavad Gita, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Active pairwise arguments: 3
- Dormant arguments: 12
- Adjacent covers: 5
- Anchors: 2
- Densest sample: “It went into Han Yul's chest, under the ribs, where the book kept its margin.”

### Chapter Three — The Still Small Voice

- File: `03-the-still-small-voice.md`
- Active jurisdiction: **The 3-Book Council: Bible, Tripitaka, and Tao**
- Mentioned jurisdiction: The 5-Book Council: Bible, Tripitaka, Gita, Avesta, and Tao
- State: Reality is being addressed, emptied, and subtracted at once.
- Governing question: Buddhist emptiness ends suffering; Tao emptiness makes room.
- Active books: The Bible, The Tripitaka, The Tao Te Ching
- Mentioned books: The Bible, The Tripitaka, The Bhagavad Gita, The Avesta, The Tao Te Ching
- Active pairwise arguments: 3
- Dormant arguments: 7
- Adjacent covers: 5
- Anchors: 2
- Densest sample: “Translate." "It said no." "That's all?" "That's all." Beop-jin said, "A no is a name." Seo-ah said, "A no is a person." The book under Han Yul's ribs turned a page.”

### Chapter One — The Book in the Ribs

- File: `01-the-book-in-the-ribs.md`
- Active jurisdiction: **The Tao Alone**
- Mentioned jurisdiction: The Total Library
- State: Reality is being subtracted: the name is in question.
- Governing question: What remains when the name is removed?
- Active books: The Tao Te Ching
- Mentioned books: The Bible, The Quran, The Tripitaka, The Bhagavad Gita, The Avesta, The Poetic Edda, The Popol Vuh, The Tao Te Ching
- Active pairwise arguments: 0
- Dormant arguments: 28
- Adjacent covers: 7
- Anchors: 2
- Densest sample: “The Quran's recitation does not argue with the Tao; it makes the Tao's words feel like a translation of something that was already said better.”

