"""Mythos: compile a cosmology into constrained poetry."""

from .babel import Coordinate, coordinate_for
from .brief import PoeticBrief, compile_brief
from .critic import WEIGHTS, Critique, critique
from .form import assemble
from .generate import GenerationResult, compose, generate
from .seed import Cosmology, load

__all__ = [
    "Coordinate",
    "coordinate_for",
    "PoeticBrief",
    "compile_brief",
    "WEIGHTS",
    "Critique",
    "critique",
    "assemble",
    "GenerationResult",
    "compose",
    "generate",
    "Cosmology",
    "load",
]

__version__ = "0.1.0"
