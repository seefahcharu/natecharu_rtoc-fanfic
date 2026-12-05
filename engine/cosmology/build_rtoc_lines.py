"""Build the RToC line bank with computed rhyme keys.

Run from the repository root:

    .venv/bin/python cosmology/build_rtoc_lines.py
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from mythos.prosody import rhyme_key

# (text, stage, tradition, voice)
LINES: list[tuple[str, str, str | None, str | None]] = [
    # ---------------------------------------------------------------- nothing
    ("Before the ledger, a margin of stone.", "nothing", None, None),
    ("A thought before the thinker was a bone.", "nothing", None, None),
    ("The blank label waits for a name.", "nothing", None, None),
    ("The dark before the ledger is the same.", "nothing", None, None),
    ("The dark is not a punishment, only a page.", "nothing", None, None),
    ("No hand has turned the page, yet it has no age.", "nothing", None, None),
    ("A door without a wall stands open.", "nothing", None, None),
    ("The case has no lock; the glass is open.", "nothing", None, None),
    ("The empty jar was never mine to keep.", "nothing", None, None),
    ("The well beneath it is dark and deep.", "nothing", None, None),
    ("Nothing was written in the ledger, and nothing was owed.", "nothing", None, None),
    ("The first silence was a road, yet it was a load.", "nothing", None, None),
    ("No case, no glass, no curator's glove.", "nothing", None, None),
    ("Only a room with a chair and no love.", "nothing", None, None),
    ("The first silence was a room with no floor.", "nothing", None, None),
    ("The ledger was a house with no door.", "nothing", None, None),
    # ---------------------------------------------------------------- strings
    ("One note is plucked and the dark has a spine.", "strings", None, None),
    ("The chord is a line that the world must align.", "strings", None, None),
    ("A string is a promise the silence must keep.", "strings", None, None),
    ("It vibrates awake while the stone is asleep.", "strings", None, None),
    ("The first word was a tremor in the bone.", "strings", None, None),
    ("It made a small room and left it alone.", "strings", None, None),
    ("The note splits in two and the two become rain.", "strings", None, None),
    ("The pattern is a cage that remembers the chain.", "strings", None, None),
    ("A chord is a hand that has no bone.", "strings", None, None),
    ("It holds up the sky and calls it a stone.", "strings", None, None),
    # ---------------------------------------------------------------- cosmos
    ("The skull is a sky with a pale sun pinned.", "cosmos", None, None),
    ("The fields go gray and the road is thinned.", "cosmos", None, None),
    ("A ledger waits on a table of stone.", "cosmos", None, None),
    ("The names are seeds that were never sown.", "cosmos", None, None),
    ("The palace has cases with labels of glass.", "cosmos", None, None),
    ("The curator's gloves are learning to pass.", "cosmos", None, None),
    ("The bone-colored sky is a lid on the grass.", "cosmos", None, None),
    ("The eye in the lid is a stone in a glass.", "cosmos", None, None),
    ("The platform is warm, yet it is the tongue of a mouth.", "cosmos", None, None),
    ("The road goes north and the road goes south.", "cosmos", None, None),
    # ---------------------------------------------------------------- life
    ("A boy in a ditch has a root in his chest.", "life", None, None),
    ("The tweezers are quick, yet they open the chest.", "life", None, None),
    ("The sword has a name that is heavier than steel.", "life", None, None),
    ("The man with the sword has forgotten the steel.", "life", None, None),
    ("The bandit counts teeth on a necklace of bone.", "life", None, None),
    ("He takes with a knife, yet calls the wound his own.", "life", None, None),
    ("The red gate is wet; the knives are awake.", "life", None, None),
    ("The world is a ledger, yet the sword can take.", "life", None, None),
    ("A spiritual root is a fire in the blood.", "life", None, None),
    ("The hungry will call it a gift from the mud.", "life", None, None),
    # ---------------------------------------------------------------- divine: dao
    ("The way that can be spoken is not the stone.", "divine", "dao", None),
    ("The name that can be named is a bone.", "divine", "dao", None),
    ("The valley is low and the river runs through.", "divine", "dao", None),
    ("It does not command; it makes room for the new.", "divine", "dao", None),
    ("The soft grass survives when the hard stone is broken.", "divine", "dao", None),
    ("The wheel turns on the space that was never spoken.", "divine", "dao", None),
    # ---------------------------------------------------------------- divine: buddha
    ("Form is a bowl, yet a stone is inside.", "divine", "buddha", None),
    ("The raft is abandoned; the river is wide.", "divine", "buddha", None),
    ("The self is a knot in the rope of desire.", "divine", "buddha", None),
    ("The fire goes out and the knot is not fire.", "divine", "buddha", None),
    ("The wound is not yours, and the medicine is plain.", "divine", "buddha", None),
    ("The raft is still floating; the shore is the rain.", "divine", "buddha", None),
    # ---------------------------------------------------------------- divine: christ
    ("The Word was before the first page was a name.", "divine", "christ", None),
    ("The Lord is not a bigger flame.", "divine", "christ", None),
    ("The angel comes in a grandmother's coat.", "divine", "christ", None),
    ("It announces the child and it does not gloat.", "divine", "christ", None),
    ("The cross is a door that was opened by blood.", "divine", "christ", None),
    ("The tomb is a room that was never the flood.", "divine", "christ", None),
    # ---------------------------------------------------------------- divine: prophet
    ("I shall be the prophet of Eden and Earth.", "divine", "christ", "prophet"),
    ("The Firmament waits for the word of its worth.", "divine", "christ", "prophet"),
    ("Peace to all phenomena, under the sky.", "divine", "christ", "prophet"),
    ("Nothing is mine, not the bread or the sky.", "divine", "christ", "prophet"),
    # ---------------------------------------------------------------- vessel
    ("The book in the ribs is a margin of white.", "vessel", None, None),
    ("It turns in the dark and it reads by its light.", "vessel", None, None),
    ("The jar is a cup that was made to be broken.", "vessel", None, None),
    ("The crack lets the light in; the light is a token.", "vessel", None, None),
    ("My hands are not mine, but they know how to hold.", "vessel", None, None),
    ("The loan is not mine, yet the jar is gold.", "vessel", None, None),
    ("The page in my mouth is a name I forgot.", "vessel", None, None),
    ("The book keeps a margin for what I am not.", "vessel", None, None),
    ("The vessel is empty and therefore can hold.", "vessel", None, None),
    ("The guest is not late, and the guest has gold.", "vessel", None, None),
    ("The jar is a door that is learning to close.", "vessel", None, None),
    ("The guest in the glass is a river that glows.", "vessel", None, None),
    # ---------------------------------------------------------------- return
    ("The door is a mouth that is learning to close.", "return", None, None),
    ("The rain comes back as a river that glows.", "return", None, None),
    ("The name comes off and the thing remains.", "return", None, None),
    ("The world is a field and the field is in chains.", "return", None, None),
    ("I leave the light where I found it before.", "return", None, None),
    ("I do not look back at the door or the floor.", "return", None, None),
    ("The open hand gives what the closed hand has kept.", "return", None, None),
    ("The guest leaves a jar, and the guest has not wept.", "return", None, None),
    ("The road was not mine, but the walking was real.", "return", None, None),
    ("The wound is a door, and the door has to heal.", "return", None, None),
    ("The shelf is a rib and the rib is a light.", "return", None, None),
    ("The name on the label is faded to white.", "return", None, None),
]


def main() -> None:
    rows = []
    for text, stage, tradition, voice in LINES:
        row = {"text": text, "stage": stage, "rhyme": rhyme_key(text)}
        if tradition:
            row["tradition"] = tradition
        if voice:
            row["voice"] = voice
        rows.append(row)

    out = Path(__file__).with_name("rtoc-lines.json")
    out.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} lines to {out}")
    stage_counts = Counter(row["stage"] for row in rows)
    print("stages:", dict(stage_counts))
    for stage in ("nothing", "strings", "cosmos", "life", "divine", "vessel", "return"):
        keys = Counter(row["rhyme"] for row in rows if row["stage"] == stage)
        weak = {key: count for key, count in keys.items() if count < 2}
        print(f"{stage}: {len(keys)} rhyme keys; weak={weak}")
    for tradition in ("dao", "buddha", "christ"):
        keys = Counter(
            row["rhyme"]
            for row in rows
            if row["stage"] == "divine" and row.get("tradition") == tradition
        )
        weak = {key: count for key, count in keys.items() if count < 2}
        print(f"divine/{tradition}: {len(keys)} rhyme keys; weak={weak}")


if __name__ == "__main__":
    main()
