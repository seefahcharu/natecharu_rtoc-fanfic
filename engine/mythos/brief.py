"""Compile a cosmology and a shelf coordinate into a PoeticBrief.

The brief is the contract between the world and the poem:

- cosmology supplies the truth (stages, traditions, disagreements, images);
- the brief supplies the constraints (arc, lens, tone, refrain, forbidden merges);
- the poet supplies the transformation.

A brief never merges the traditions. It either chooses one lens and stays inside
it, or chooses the ``tension`` lens and keeps at least two traditions distinct.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import random

from jinja2 import Environment, PackageLoader

from .babel import Coordinate, coordinate_for, seed_for
from .seed import Cosmology

_ENV = Environment(
    loader=PackageLoader("mythos", "templates"),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
)
_BRIEF_TEMPLATE = _ENV.get_template("brief.j2")

LENSES = ("dao", "buddha", "christ", "tension")

ARC = (
    ("nothing", "strings"),
    ("cosmos", "life"),
    ("divine",),
    ("vessel", "return"),
)


@dataclass(frozen=True)
class PoeticBrief:
    shelf: Coordinate
    seed: int
    lens: str
    tone: str
    voice: str
    form: str
    refrain: str
    arc: tuple[tuple[str, ...], ...]
    chosen_images: tuple[str, ...]
    tension_ids: tuple[str, ...]
    instruction: str
    rhyme_scheme: tuple[str, ...] = ("XAXA", "XAXA", "XAXA", "ABAC")
    max_syllables: int = 13

    @property
    def lens_name(self) -> str:
        return "tension" if self.lens == "tension" else self.lens

    def to_dict(self) -> dict[str, object]:
        return {
            "shelf": self.shelf.to_dict(),
            "seed": self.seed,
            "lens": self.lens,
            "tone": self.tone,
            "voice": self.voice,
            "form": self.form,
            "refrain": self.refrain,
            "arc": [list(stage_ids) for stage_ids in self.arc],
            "images": list(self.chosen_images),
            "tensions": list(self.tension_ids),
            "instruction": self.instruction,
        }


def compile_brief(
    cosmology: Cosmology,
    coordinate: Coordinate | None = None,
    *,
    seed: int | str | None = None,
    lens: str | None = None,
    tone: str | None = None,
    voice: str | None = None,
) -> PoeticBrief:
    if coordinate is None:
        coordinate = coordinate_for(seed if seed is not None else 0)
    brief_seed = seed_for(coordinate)
    rng = random.Random(brief_seed)

    # Tension is weighted up: the whole point is to keep the three voices audible.
    chosen_lens = lens or rng.choices(
        ["dao", "buddha", "christ", "tension"], weights=[22, 22, 22, 34], k=1
    )[0]
    if chosen_lens not in LENSES:
        raise ValueError(f"unknown lens {chosen_lens!r}; expected one of {LENSES}")

    chosen_tone = tone or rng.choice(sorted(cosmology.tones))
    if chosen_tone not in cosmology.tones:
        raise ValueError(f"unknown tone {chosen_tone!r}")

    voice_weights = {"tourist": 50, "owner": 28, "witness": 22}
    if "prophet" in cosmology.roles:
        # RToC-style cosmologies add a prophetic voice without changing the
        # default Tourist/Owner/Witness distribution for the original seed.
        voice_weights["prophet"] = 30
    available_voices = [name for name in voice_weights if name in cosmology.roles]
    chosen_voice = voice or rng.choices(
        available_voices,
        weights=[voice_weights[name] for name in available_voices],
        k=1,
    )[0]
    if chosen_voice not in cosmology.roles:
        raise ValueError(f"unknown voice {chosen_voice!r}; expected one of {sorted(cosmology.roles)}")

    if chosen_voice == "tourist":
        tourist_refrains = [
            refrain
            for refrain in cosmology.refrains
            if any(term in refrain.lower() for term in ("guest", "road", "home", "place", "hands"))
        ]
        refrain = rng.choice(tourist_refrains or cosmology.refrains)
    else:
        refrain = rng.choice(cosmology.refrains)
    form = rng.choice(cosmology.forms)

    images: list[str] = []
    if chosen_lens == "tension":
        for tradition_id in ("dao", "buddha", "christ"):
            images.extend(cosmology.traditions[tradition_id].images)
    else:
        images.extend(cosmology.traditions[chosen_lens].images)
    images.extend(cosmology.roles[chosen_voice].images)
    for stage in cosmology.stages.values():
        images.extend(stage.images)
    unique_images = list(dict.fromkeys(images))
    rng.shuffle(unique_images)
    chosen_images = tuple(unique_images[:6])

    if chosen_lens == "tension":
        tension_ids = tuple(cosmology.tensions)
    else:
        tension_ids = (rng.choice(list(cosmology.tensions)),)

    instruction = _render_instruction(
        cosmology, chosen_lens, chosen_tone, chosen_voice, refrain, chosen_images, tension_ids
    )

    return PoeticBrief(
        shelf=coordinate,
        seed=brief_seed,
        lens=chosen_lens,
        tone=chosen_tone,
        voice=chosen_voice,
        form=form,
        refrain=refrain,
        arc=ARC,
        chosen_images=chosen_images,
        tension_ids=tension_ids,
        instruction=instruction,
    )


def _render_instruction(
    cosmology: Cosmology,
    lens: str,
    tone: str,
    voice: str,
    refrain: str,
    images: tuple[str, ...],
    tension_ids: tuple[str, ...],
) -> str:
    if lens == "tension":
        doctrine = (
            "Hold at least two traditions in view. Do not reconcile them into one "
            "wisdom. The Dao has no lord; the Buddha's nirvana is not a throne; the "
            "Christian God is a person who speaks. Keep the disagreement visible."
        )
    else:
        tradition = cosmology.traditions[lens]
        doctrine = (
            f"Stay inside {tradition.name}. Its claim: {tradition.claim} "
            f"Destination: {tradition.destination} "
            f"Do not let it become another tradition: {'; '.join(tradition.forbidden_merges)}."
        )

    role = cosmology.roles[voice]
    tension_text = " ".join(cosmology.tensions[tid].question for tid in tension_ids)
    return _BRIEF_TEMPLATE.render(
        cosmology_name=cosmology.name,
        tone=tone,
        tone_instruction=cosmology.tones[tone].get("instruction", ""),
        role_name=role.name,
        role_claim=role.claim,
        role_paradox=role.paradox,
        doctrine=doctrine,
        tension_text=tension_text,
        images=", ".join(images),
        refrain=refrain,
        forbidden="; ".join(cosmology.cliche[:8]),
    ).strip()


def brief_from_seed(cosmology: Cosmology, seed: int | str) -> PoeticBrief:
    return compile_brief(cosmology, coordinate_for(seed))
