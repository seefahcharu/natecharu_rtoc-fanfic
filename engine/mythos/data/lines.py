"""Prior-rich line bank.

These are authored fragments, not generated text. The generator recombines and
selects them; the critic decides what survives. Every line carries a stage, an
optional tradition, and a rhyme key so the form can assemble quatrains without a
large pronunciation model.

This is deliberate: an infinite-monkey generator that starts from random letters
is mostly noise. A generator that starts from a bank of concrete, cosmology-shaped
lines and then selects under constraints is the "surface good from bad" move.
"""

from __future__ import annotations

LINES: tuple[dict, ...] = (
    # ------------------------------------------------------------------ nothing
    {"text": "Before the first word, a room without walls.", "stage": "nothing", "rhyme": "WALLS"},
    {"text": "No clock, no dust, no floor to hold a name.", "stage": "nothing", "rhyme": "RAIN"},
    {"text": "The dark was not a punishment, only a premise.", "stage": "nothing", "rhyme": "PREMISE"},
    {"text": "A zero held its breath and did not need to breathe.", "stage": "nothing", "rhyme": "SEA"},
    {"text": "No thing claimed the dark, and the dark claimed nothing.", "stage": "nothing", "rhyme": "NOTHING"},
    {"text": "No hunger in the void, only a door left open.", "stage": "nothing", "rhyme": "OPEN"},
    {"text": "Nothing had to stay, and nothing had to belong.", "stage": "nothing", "rhyme": "LONG"},
    {"text": "The empty jar was never blown or broken.", "stage": "nothing", "rhyme": "OPEN"},

    # ------------------------------------------------------------------ strings
    {"text": "A single string was plucked, and the dark learned to ring.", "stage": "strings", "rhyme": "STRING"},
    {"text": "Vibrations became atoms, atoms became rain.", "stage": "strings", "rhyme": "RAIN"},
    {"text": "One note split into water, stone, and breath.", "stage": "strings", "rhyme": "BREATH"},
    {"text": "The universe is a chord held in a borrowed throat.", "stage": "strings", "rhyme": "NOTE"},
    {"text": "Fields ripple where no instrument is seen.", "stage": "strings", "rhyme": "SEA"},
    {"text": "Each particle is a note someone forgot to stop.", "stage": "strings", "rhyme": "STOP"},
    {"text": "Matter is music that learned to keep its shape.", "stage": "strings", "rhyme": "SHAPE"},
    {"text": "What sang had no mouth; what listened had no ear.", "stage": "strings", "rhyme": "EAR"},

    # ------------------------------------------------------------------ cosmos
    {"text": "Stars burned their names into the patient dark.", "stage": "cosmos", "rhyme": "DARK"},
    {"text": "A planet cooled enough to hold a question.", "stage": "cosmos", "rhyme": "UN"},
    {"text": "Rain fell on stone before there was a word for rain.", "stage": "cosmos", "rhyme": "RAIN"},
    {"text": "The ocean learned the sky by heart and gave it back.", "stage": "cosmos", "rhyme": "BACK"},
    {"text": "Light crossed a billion years to touch one leaf.", "stage": "cosmos", "rhyme": "LEAF"},
    {"text": "The moon kept its cold counsel over the tide.", "stage": "cosmos", "rhyme": "TIDE"},
    {"text": "Dust from a dead star became the salt of the sea.", "stage": "cosmos", "rhyme": "SEA"},
    {"text": "Gravity wrote its law in the falling of a stone.", "stage": "cosmos", "rhyme": "STONE"},

    # ------------------------------------------------------------------ life
    {"text": "Then something opened its eyes and was afraid.", "stage": "life", "rhyme": "AFRAID"},
    {"text": "A cell divided, and the world grew a witness.", "stage": "life", "rhyme": "WITNESS"},
    {"text": "The first hunger was also the first address.", "stage": "life", "rhyme": "DRESS"},
    {"text": "A hand reached out and found the world resist.", "stage": "life", "rhyme": "WITNESS"},
    {"text": "Life is the universe learning to touch its own face.", "stage": "life", "rhyme": "GLASS"},
    {"text": "A mouth tasted salt and asked where it had been.", "stage": "life", "rhyme": "SEA"},
    {"text": "The animal looked up and named the horizon.", "stage": "life", "rhyme": "UN"},
    {"text": "The eye made a horizon, and it looked back.", "stage": "life", "rhyme": "BACK"},

    # ------------------------------------------------------------------ tourist
    # The wandering speaker. These lines can appear in a tourist-voiced brief;
    # they are not a fourth tradition and do not resolve the three.
    {"text": "A stranger beneath familiar stars,", "stage": "nothing", "voice": "tourist", "rhyme": "STAR"},
    {"text": "with no kingdom and no throne.", "stage": "nothing", "voice": "tourist", "rhyme": "STONE"},
    {"text": "I arrived with empty hands and open eyes.", "stage": "nothing", "voice": "tourist", "rhyme": "EYES"},
    {"text": "The stars I praise are made of me.", "stage": "cosmos", "voice": "tourist", "rhyme": "SEA"},
    {"text": "I am the universe looking back.", "stage": "life", "voice": "tourist", "rhyme": "BACK"},
    {"text": "A guest of the dust, a student of the light.", "stage": "cosmos", "voice": "tourist", "rhyme": "LIGHT"},
    {"text": "Everywhere I walk, the dust is made of light.", "stage": "life", "voice": "tourist", "rhyme": "LIGHT"},
    {"text": "I visited heaven, walked through hell,", "stage": "vessel", "voice": "tourist", "rhyme": "HELL"},
    {"text": "and called no place my own.", "stage": "vessel", "voice": "tourist", "rhyme": "STONE"},
    {"text": "Yet everywhere my footsteps fell,", "stage": "return", "voice": "tourist", "rhyme": "HELL"},
    {"text": "the world became my home.", "stage": "return", "voice": "tourist", "rhyme": "HOME"},
    {"text": "I leave the road; the road was never home.", "stage": "return", "voice": "tourist", "rhyme": "HOME"},
    {"text": "Every road I take is borrowed ground.", "stage": "return", "voice": "tourist", "rhyme": "GROUND"},
    {"text": "I leave no flag; I claim no ground.", "stage": "return", "voice": "tourist", "rhyme": "GROUND"},
    {"text": "I leave the room as I found it: lit.", "stage": "return", "voice": "tourist", "rhyme": "LIT"},

    # ------------------------------------------------------------------ dao
    {"text": "The river does not ask who taught it how to flow.", "stage": "divine", "tradition": "dao", "rhyme": "OWE"},
    {"text": "The way is not a lord; it has no ear for praise.", "stage": "divine", "tradition": "dao", "rhyme": "RAIN"},
    {"text": "Water finds the low place and calls it home.", "stage": "divine", "tradition": "dao", "rhyme": "HOME"},
    {"text": "Let the mud settle; do not stir the pond.", "stage": "divine", "tradition": "dao", "rhyme": "POND"},
    {"text": "Nothing is forced, and nothing is left undone.", "stage": "divine", "tradition": "dao", "rhyme": "UN"},
    {"text": "The valley is empty; it can hold the spring.", "stage": "divine", "tradition": "dao", "rhyme": "STRING"},
    {"text": "A wheel turns because the center is empty.", "stage": "divine", "tradition": "dao", "rhyme": "SEA"},
    {"text": "Do not carve the block; let the grain remain.", "stage": "divine", "tradition": "dao", "rhyme": "RAIN"},
    {"text": "The softest thing outlasts the hard and does not strain.", "stage": "divine", "tradition": "dao", "rhyme": "RAIN"},
    {"text": "The way gives without a ledger and keeps no throne.", "stage": "divine", "tradition": "dao", "rhyme": "STONE"},

    # ------------------------------------------------------------------ buddha
    {"text": "Nirvana: the fire going out, not a place.", "stage": "divine", "tradition": "buddha", "rhyme": "GLASS"},
    {"text": "The lotus opens in the mud and shows its face.", "stage": "divine", "tradition": "buddha", "rhyme": "GLASS"},
    {"text": "Craving is a thirst that will not leave a trace.", "stage": "divine", "tradition": "buddha", "rhyme": "GLASS"},
    {"text": "Nothing is permanent, not even the one who sees.", "stage": "divine", "tradition": "buddha", "rhyme": "SEA"},
    {"text": "Let go of the name; the river will carry you free.", "stage": "divine", "tradition": "buddha", "rhyme": "SEA"},
    {"text": "The wound and the medicine are both empty of me.", "stage": "divine", "tradition": "buddha", "rhyme": "SEA"},
    {"text": "The raft is for crossing; do not carry it back.", "stage": "divine", "tradition": "buddha", "rhyme": "BACK"},
    {"text": "The hand that closes on the world begins to lack.", "stage": "divine", "tradition": "buddha", "rhyme": "BACK"},
    {"text": "The Buddha saw the self was a knot of wanting.", "stage": "divine", "tradition": "buddha", "rhyme": "WANTING"},
    {"text": "The lotus opens in the mud it was rooted in.", "stage": "divine", "tradition": "buddha", "rhyme": "IN"},

    # ------------------------------------------------------------------ christ
    {"text": "The Word was in the beginning, and not alone.", "stage": "divine", "tradition": "christ", "rhyme": "STONE"},
    {"text": "The stone was rolled away, and the morning kept its own.", "stage": "divine", "tradition": "christ", "rhyme": "STONE"},
    {"text": "Christ washed the feet of the one who would betray him.", "stage": "divine", "tradition": "christ", "rhyme": "HIM"},
    {"text": "The Lord is not a law; the Lord is a face.", "stage": "divine", "tradition": "christ", "rhyme": "GLASS"},
    {"text": "Grace falls like rain on the just and the unjust.", "stage": "divine", "tradition": "christ", "rhyme": "TRUST"},
    {"text": "Forgive us the debt we keep counting in the dark.", "stage": "divine", "tradition": "christ", "rhyme": "DARK"},
    {"text": "Love your neighbor, though the neighbor is a stranger.", "stage": "divine", "tradition": "christ", "rhyme": "STRANGER"},
    {"text": "The prodigal rehearsed, and the father ran.", "stage": "divine", "tradition": "christ", "rhyme": "RAIN"},
    {"text": "The kingdom comes quietly, without a spark.", "stage": "divine", "tradition": "christ", "rhyme": "DARK"},
    {"text": "The father runs before the speech is done.", "stage": "divine", "tradition": "christ", "rhyme": "GLASS"},

    # ------------------------------------------------------------------ tension
    {"text": "One says: be still. One says: come home. One says: let go.", "stage": "divine", "tradition": "tension", "rhyme": "OWE"},
    {"text": "The river does not pray, and the chapel does not flow.", "stage": "divine", "tradition": "tension", "rhyme": "OWE"},
    {"text": "Do not braid the three into one thread of gold.", "stage": "divine", "tradition": "tension", "rhyme": "OLD"},
    {"text": "Keep the disagreement; it is the shape of the light.", "stage": "divine", "tradition": "tension", "rhyme": "LIGHT"},
    {"text": "The Buddha would not bless the world; he would wake it.", "stage": "divine", "tradition": "tension", "rhyme": "WAKE"},
    {"text": "The Lord speaks; the Way is silent; the Buddha, quiet.", "stage": "divine", "tradition": "tension", "rhyme": "QUIET"},
    {"text": "Let each answer keep its own unborrowed name.", "stage": "divine", "tradition": "tension", "rhyme": "RAIN"},
    {"text": "Three doors, and no one has measured the room behind them.", "stage": "divine", "tradition": "tension", "rhyme": "THEM"},
    {"text": "No one has walked all three roads in a single night.", "stage": "divine", "tradition": "tension", "rhyme": "LIGHT"},
    {"text": "The Lord keeps a promise; the Way keeps no claim.", "stage": "divine", "tradition": "tension", "rhyme": "RAIN"},

    # ------------------------------------------------------------------ vessel
    {"text": "My body is a jar with a crack I did not choose.", "stage": "vessel", "rhyme": "OWE"},
    {"text": "I hold the light the way a cup holds rainwater.", "stage": "vessel", "rhyme": "WATER"},
    {"text": "The glass came from sand; the sand came from a star.", "stage": "vessel", "rhyme": "STAR"},
    {"text": "The jar is not the water, the water not mine.", "stage": "vessel", "rhyme": "MINE"},
    {"text": "Empty hands are not the same as empty hearts.", "stage": "vessel", "rhyme": "STAR"},
    {"text": "What I own is on loan from earlier hands.", "stage": "vessel", "rhyme": "OWE"},
    {"text": "The vessel breaks, and the light goes back to the light.", "stage": "vessel", "rhyme": "LIGHT"},
    {"text": "A cracked cup still carries water to the thirsty.", "stage": "vessel", "rhyme": "SEA"},
    {"text": "I carry what I cannot keep, and set it down.", "stage": "vessel", "rhyme": "OWE"},
    {"text": "The jar is small; the light was never its own.", "stage": "vessel", "rhyme": "STONE"},

    # ------------------------------------------------------------------ return
    {"text": "Rain returns to the sky by way of the sea.", "stage": "return", "rhyme": "SEA"},
    {"text": "The river does not grieve its name in the ocean.", "stage": "return", "rhyme": "OCEAN"},
    {"text": "What was borrowed is carried back without a receipt.", "stage": "return", "rhyme": "RECEIPT"},
    {"text": "Fire goes out, the child comes home, water returns.", "stage": "return", "rhyme": "RETURN"},
    {"text": "No one has sent back a report from the far shore.", "stage": "return", "rhyme": "OWE"},
    {"text": "The last note is not lost; it is returned to the string.", "stage": "return", "rhyme": "STRING"},
    {"text": "I do not know the address; nothing is lost.", "stage": "return", "rhyme": "LOST"},
    {"text": "The journey ends where it began: an open hand.", "stage": "return", "rhyme": "HAND"},
    {"text": "What the river borrowed, the sky will return.", "stage": "return", "rhyme": "RETURN"},
    {"text": "The sea gives back the sun it never meant to keep.", "stage": "return", "rhyme": "DEEP"},
    {"text": "Some call it nirvana, some the Lord's house, some sleep.", "stage": "return", "rhyme": "DEEP"},
    {"text": "Fire goes out, the child comes home, water finds the sea.", "stage": "return", "rhyme": "SEA"},
)
