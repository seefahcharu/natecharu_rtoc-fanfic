# Cosmology → Poetry

A local-first engine that compiles a cosmology into constrained poetry, then argues
with the result.

The principle is simple:

> **The cosmology supplies the truth. The poetic tradition supplies the form. The
> engine supplies the transformation.**

This is not a chatbot wrapper. The deterministic core runs without a model. An LLM
is an optional revision adapter, off by default and localhost-only unless you
explicitly allow a remote endpoint.

The seed mythology is **The Owner of Nothing**: nothingness, vibrating strings,
cosmos, life, the divine question, the sacred vessel, and return. Its central
sentence is:

> Nothing belongs to me, yet everything is worthy of my care.
>
> 萬物皆借，萬物皆愛。

The wandering speaker is **the Tourist**: a guest who arrives without possessing
the world, is made of the same stardust they admire, and eventually leaves. The
**Owner of Nothing** is the realization the Tourist arrives at, not a fourth
religion and not a synthesis of the other three.

---

## What it actually does

```
shelf coordinate (Babel hash)
        │
        ▼
  PoeticBrief  ◄── seed cosmology: stages, traditions, disagreements, clichés
        │
        ▼
  candidate drafts  ◄── prior-rich line bank + form constraints
        │
        ▼
  critic v0  ── 25% emotion · 20% imagery · 20% music · 20% coherence · 15% economy
        │
        ▼
  quality-diversity archive: best poem per (lens × tone × voice)
```

Four subsystems, as specified:

| Subsystem | In this repo |
|---|---|
| Philosopher | `mythos/seed.py` + `mythos/brief.py`: loads the cosmology and compiles a doctrinal brief |
| Poet | `mythos/form.py` + `mythos/data/lines.py`: assembles four quatrains; `mythos/llm.py` is an optional revision adapter |
| Musician | `mythos/prosody.py`: CMUdict syllables and rhyme parts via `pronouncing`, with a fallback |
| Critic | `mythos/critic.py`: weighted score, weakest line, penalties, concrete revision demands |

The archive is the technical reading of **wuwei**: do not force one scalar winner.
Keep a shelf of diverse elites and let the user walk the shelf.

---

## The form

Four quatrains with a refrain:

```
stanza 1   x A x A     nothing / strings
stanza 2   x A x A     cosmos / life
stanza 3   x A x A     the divine question
stanza 4   A x A R     vessel / return, R = refrain
```

`x` is unrhymed but still scanned. The refrain is verbatim. Lines target 11–12
syllables, with a hard critic penalty above 13 and an archive that prefers drafts
that can be said in one breath.

---

## Doctrine is not decoration

The seed contains a disagreement graph. The engine never merges the three
traditions into one "wisdom":

- **Daoism**: the Way is not a creator or a lord; it does not command or answer prayer.
- **Buddhism**: nirvana is the fire going out, not a throne and not a personal heaven;
  there is no permanent self that returns to a creator.
- **Christianity**: God is personal, speaks, gives grace, and calls the person home.

A brief is either **single-lens** (stay inside one tradition) or **tension**
(hold at least two distinct traditions in view). The critic penalises:

- syncretism collapse ("all paths lead", "many names for the same", "we are all one");
- doctrinal leakage in a single-lens poem;
- a tension poem that uses fewer than two traditions;
- clichés ("cosmic dance", "eternal tapestry", "ancient wisdom", ...);
- abstraction at the end of the poem;
- fewer than three concrete images;
- a poem with no turn and no named weakest line.

---

## Yoinked, not rebuilt

| Component | Source | License | Role |
|---|---|---|---|
| `pronouncing` / `cmudict` | <https://github.com/bootphon/pronouncing>, <https://github.com/cmusphinx/cmudict> | BSD-2-Clause | Syllable counts and rhyme parts from CMUdict |
| `typer` | <https://github.com/fastapi/typer> | MIT | CLI |
| `rich` | <https://github.com/Textualize/rich> | MIT | Terminal output, tables, panels |
| `jinja2` | <https://github.com/pallets/jinja> | BSD-3-Clause | Brief and revision prompt templates |
| `ribs` (optional) | <https://github.com/icaros-usc/pyribs> | MIT | `GridArchive` MAP-Elites acceptance when installed |
| Borges's Library of Babel | <https://en.wikipedia.org/wiki/The_Library_of_Babel> | public-domain idea | Lazy shelf index, not exhaustive storage |
| Oulipo / Queneau | <https://en.wikipedia.org/wiki/Oulipo> | public-domain idea | Constraint-first composition |
| Mac Low / Cage | <https://en.wikipedia.org/wiki/Jackson_Mac_Low> | public-domain idea | Reading-through and selection as composition |

The line bank in `mythos/data/lines.py` is authored seed material for this
mythology, not scraped copyrighted lyrics. The engine is glue around it, not a
claim that a stochastic parrot wrote the tradition.

### Why `ribs` is optional

`ribs` pulls `numba`, which does not yet publish wheels for every new Python
version. On Python 3.14 the install may fail; the archive then uses the same
niche grid as a dict fallback and reports `dict fallback` in its summary. Install
`ribs` on Python 3.11–3.13 to get `ribs.GridArchive` as the acceptance rule.

---

## Install

```bash
cd ~/cosmology-poetry
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Optional QD backend (if your Python has wheels):

```bash
.venv/bin/python -m pip install ribs
```

## Run

```bash
./run.sh compose --seed 42
./run.sh generate --seed 42 --iterations 20 --candidates 6 --top 6
./run.sh babel --seed 42
./run.sh archive --path out/archive.json --top 3
```

`generate` walks many shelves, evaluates candidates, keeps the best poem per niche,
and saves `out/archive.json`. `compose` stays on one shelf.

Force a lens, tone, or voice:

```bash
./run.sh compose --seed 7 --lens tension --tone hymn --voice tourist
./run.sh generate --seed 7 --lens dao --tone plain --voice owner
```

Critique an existing poem:

```bash
./run.sh critique --seed 42 --file my_poem.txt
./run.sh critique --seed 42 --text "A stranger beneath familiar stars,
with no kingdom and no throne."
```

Critique reads a fragment honestly: it scores only the lines present and reports the
missing lines as an incomplete form rather than naming a blank line as the weakest.

JSON for glue:

```bash
./run.sh compose --seed 42 --json
```

### Example

```text
The universe is a chord held in a borrowed throat.
The empty jar was never blown or broken.
A zero held its breath and did not need to breathe.
No hunger in the void, only a door left open.

Stars burned their names into the patient dark.
A cell divided, and the world grew a witness.
Then something opened its eyes and was afraid.
A hand reached out and found the world resist.

Let go of the name; the river will carry you free.
The kingdom comes quietly, without a spark.
The river does not ask who taught it how to flow.
Forgive us the debt we keep counting in the dark.

A cracked cup still carries water to the thirsty.
My body is a jar with a crack I did not choose.
Rain returns to the sky by way of the sea.
I hold the loan, and open both my hands.
```

Critic: 90.9/100. Weakest line named. Demands attached. Three traditions still
distinct in the tension lens.

---

## Optional LLM revision

The deterministic poet is the poet of record. An LLM may revise a draft:

```bash
./run.sh generate --seed 42 \
  --llm-model llama3.1 \
  --llm-base-url http://127.0.0.1:11434/v1
```

The adapter posts to an OpenAI-compatible endpoint. **Non-local endpoints are
refused** unless `--allow-remote` is passed. Nothing is sent anywhere by default.

---

## Tests

```bash
.venv/bin/python -m pytest -q
```

The tests cover: deterministic Babel coordinates, brief reproducibility, form
shape, doctrine pools, real syllable/rhyme checks, cliché and syncretism
penalties, weakest-line reporting, archive elites, the Tourist voice, and an
end-to-end run.

---

## Limits

- This is an MVP, not a finished prosody engine. The line bank is small and
  authored; it will repeat itself under heavy use.
- The critic is v0. It measures what can be measured locally (images, rhyme,
  syllables, doctrine, repetition) and names what it cannot.
- The engine does not claim that the traditions agree. It also does not claim
  that a poem resolves them.
- No real-money trading, no exchange keys, and no OneDrive paths are involved.
  This repository is unrelated to the quant desk except for the same local-first
  discipline.
