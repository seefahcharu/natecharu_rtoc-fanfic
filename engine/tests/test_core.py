from __future__ import annotations

from dataclasses import replace
import json

import pytest

from mythos.archive import Archive, empty_archive
from mythos.babel import Coordinate, coordinate_for
from mythos.brief import compile_brief
from mythos.critic import critique
from mythos.form import assemble
from mythos.generate import compose, generate
from mythos.model import poem_from_text
from mythos.prosody import rhymes, syllables
from mythos.seed import load


@pytest.fixture(scope="module")
def cosmology():
    return load()


def test_seed_keeps_traditions_and_roles(cosmology):
    assert len(cosmology.stages) == 7
    assert set(cosmology.traditions) == {"dao", "buddha", "christ"}
    assert {"tourist", "owner", "witness"} <= set(cosmology.roles)
    assert cosmology.roles["tourist"].paradox
    assert len(cosmology.refrains) >= 6
    assert any("cosmic dance" == phrase for phrase in cosmology.cliche)
    assert cosmology.tensions


def test_babel_is_deterministic_and_roundtrips():
    first = coordinate_for(42)
    second = coordinate_for(42)
    different = coordinate_for(43)
    assert first == second
    assert first != different
    assert Coordinate.from_label(first.label) == first


def test_brief_is_reproducible(cosmology):
    coordinate = coordinate_for("seed-7")
    left = compile_brief(cosmology, coordinate)
    right = compile_brief(cosmology, coordinate)
    assert left == right
    assert left.refrain in left.instruction
    assert "Do not reconcile" in left.instruction or left.lens != "tension"


@pytest.mark.parametrize("lens", ["dao", "buddha", "christ", "tension"])
def test_form_shape_and_doctrinal_pool(cosmology, lens):
    brief = compile_brief(cosmology, coordinate_for(f"form-{lens}"), lens=lens)
    poem = assemble(cosmology, brief, candidate=0)
    assert len(poem.stanzas) == 4
    assert all(len(stanza.lines) == 4 for stanza in poem.stanzas)
    assert poem.lines[-1].is_refrain
    assert poem.lines[-1].text == brief.refrain
    assert len({line.text for line in poem.lines}) == 16

    if lens == "tension":
        assert len(poem.traditions) >= 2
    else:
        divine = [line for line in poem.lines if line.stage == "divine"]
        assert divine
        assert all(line.tradition == lens for line in divine)


def test_prosody_uses_cmudict():
    assert syllables("The empty jar was never blown or broken.") == 11
    assert rhymes("stone", "alone")
    assert not rhymes("stone", "river")


def test_critique_names_weakest_line_and_punishes_fog(cosmology):
    clean_brief = compile_brief(cosmology, coordinate_for("clean"), lens="dao")
    clean = max(
        (assemble(cosmology, clean_brief, candidate=index) for index in range(12)),
        key=lambda poem: critique(cosmology, poem).total,
    )
    clean_report = critique(cosmology, clean)
    assert clean_report.total > 60
    assert clean_report.weakest_line["line"] in range(1, 17)

    fog = """Before the first word, a room without walls.

The cosmic dance turns in the eternal tapestry.
All paths lead to the same light.
Nothing belongs to me; everything is lent.

The universe whispers ancient wisdom.
We are all one in the boundless tapestry.
The secret of the universe is the journey of the soul.
Nothing belongs to me; everything is lent.

Stars burned their names into the patient dark.
The moon kept its cold counsel over the tide.
A hand reached out and found the world resist.
Nothing belongs to me; everything is lent.

A cracked cup still carries water to the thirsty.
The jar is not the water, the water not mine.
Rain returns to the sky by way of the sea.
Nothing belongs to me; everything is lent."""
    fog_poem = poem_from_text(clean_brief, fog)
    fog_report = critique(cosmology, fog_poem)
    reasons = {penalty["reason"] for penalty in fog_report.penalties}
    assert "cliché" in reasons
    assert "syncretism collapse" in reasons
    assert fog_report.total < clean_report.total
    assert any("cliché" in demand.lower() for demand in fog_report.demands)


def test_critique_fragment_does_not_name_a_blank_line(cosmology):
    brief = compile_brief(cosmology, coordinate_for("fragment"), lens="christ")
    poem = poem_from_text(
        brief,
        "A stranger beneath familiar stars,\nwith no kingdom and no throne.",
    )
    report = critique(cosmology, poem)
    assert report.weakest_line["text"].strip()
    reasons = {penalty["reason"] for penalty in report.penalties}
    assert "incomplete form" in reasons
    assert any("sixteen lines" in demand for demand in report.demands)


def test_archive_keeps_best_per_niche(cosmology):
    brief = compile_brief(cosmology, coordinate_for("archive"), lens="buddha")
    poem = assemble(cosmology, brief, candidate=0)
    report = critique(cosmology, poem)

    archive = empty_archive(tones=tuple(cosmology.tones), voices=("owner", "tourist", "witness"))
    assert archive.capacity == 36
    assert archive.offer(poem, replace(report, total=50.0))
    assert archive.offer(poem, replace(report, total=90.0))
    assert not archive.offer(poem, replace(report, total=40.0))
    assert archive.cells[Archive.key(poem)]["score"] == 90.0
    assert archive.coverage == pytest.approx(1 / 36)


def test_generate_end_to_end_and_json(cosmology):
    result = generate(cosmology, seed="pytest", iterations=3, candidates=2)
    assert result.evaluated == 6
    assert 0 < result.best_critique.total <= 100
    assert result.archive.capacity == 36
    assert result.archive.cells
    payload = json.dumps(result.to_dict())
    assert '"poem"' in payload
    assert '"archive"' in payload


def test_compose_respects_forced_tourist(cosmology):
    result = compose(cosmology, seed="tourist", lens="tension", voice="tourist", candidates=24)
    assert result.best_brief.voice == "tourist"
    reasons = {penalty["reason"] for penalty in result.best_critique.penalties}
    assert "missing Tourist stance" not in reasons
