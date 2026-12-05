"""Load and validate the seed cosmology."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEED = ROOT / "cosmology" / "seed.toml"


@dataclass(frozen=True)
class Stage:
    id: str
    name: str
    symbol: str
    order: int
    question: str
    images: tuple[str, ...]
    affordances: tuple[str, ...]
    caution: str = ""


@dataclass(frozen=True)
class Tradition:
    id: str
    name: str
    short: str
    claim: str
    self: str
    destination: str
    practice: tuple[str, ...]
    images: tuple[str, ...]
    disagreements: tuple[str, ...]
    forbidden_merges: tuple[str, ...]


@dataclass(frozen=True)
class Tension:
    id: str
    question: str
    positions: dict[str, str]


@dataclass(frozen=True)
class Role:
    id: str
    name: str
    claim: str
    paradox: str
    practice: tuple[str, ...]
    images: tuple[str, ...]
    forbidden: tuple[str, ...]
    danger: str = ""


@dataclass(frozen=True)
class Cosmology:
    name: str
    version: str
    central_line: str
    chinese: str
    premise: str
    warning: str
    stages: dict[str, Stage]
    traditions: dict[str, Tradition]
    tensions: dict[str, Tension]
    roles: dict[str, Role]
    cliche: tuple[str, ...]
    abstract_words: tuple[str, ...]
    concrete_words: tuple[str, ...]
    tones: dict[str, dict[str, str]]
    refrains: tuple[str, ...]
    forms: tuple[str, ...]
    extra: dict = field(default_factory=dict)

    @property
    def stage_order(self) -> list[Stage]:
        return sorted(self.stages.values(), key=lambda s: s.order)

    def stage_id_for_order(self, order: int) -> str:
        for stage in self.stages.values():
            if stage.order == order:
                return stage.id
        raise KeyError(order)


def _tuple(value: object) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    return tuple(str(v) for v in value)  # type: ignore[arg-type]


def load(path: str | Path = DEFAULT_SEED) -> Cosmology:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    meta = data["meta"]
    lexicon = data["lexicon"]

    stages = {
        key: Stage(
            id=key,
            name=raw["name"],
            symbol=raw["symbol"],
            order=int(raw["order"]),
            question=raw["question"],
            images=_tuple(raw.get("images")),
            affordances=_tuple(raw.get("affordances")),
            caution=raw.get("caution", ""),
        )
        for key, raw in data["stages"].items()
    }

    traditions = {
        key: Tradition(
            id=key,
            name=raw["name"],
            short=raw["short"],
            claim=raw["claim"],
            self=raw["self"],
            destination=raw["destination"],
            practice=_tuple(raw.get("practice")),
            images=_tuple(raw.get("images")),
            disagreements=_tuple(raw.get("disagreements")),
            forbidden_merges=_tuple(raw.get("forbidden_merges")),
        )
        for key, raw in data["traditions"].items()
    }

    tensions = {
        raw["id"]: Tension(
            id=raw["id"],
            question=raw["question"],
            positions={
                key: raw[key] for key in ("dao", "buddha", "christ") if key in raw
            },
        )
        for raw in data.get("tensions", [])
    }

    roles = {
        key: Role(
            id=key,
            name=raw["name"],
            claim=raw["claim"],
            paradox=raw.get("paradox", ""),
            practice=_tuple(raw.get("practice")),
            images=_tuple(raw.get("images")),
            forbidden=_tuple(raw.get("forbidden")),
            danger=raw.get("danger", ""),
        )
        for key, raw in data.get("roles", {}).items()
    }

    cosmology = Cosmology(
        name=meta["name"],
        version=meta["version"],
        central_line=meta["central_line"],
        chinese=meta["chinese"],
        premise=meta["premise"],
        warning=meta["warning"],
        stages=stages,
        traditions=traditions,
        tensions=tensions,
        roles=roles,
        cliche=_tuple(lexicon.get("cliche")),
        abstract_words=_tuple(lexicon.get("abstract_words")),
        concrete_words=_tuple(lexicon.get("concrete_words")),
        tones={key: dict(raw) for key, raw in data.get("tone", {}).items()},
        refrains=_tuple(lexicon.get("refrains")),
        forms=_tuple(lexicon.get("forms")),
    )
    _validate(cosmology)
    return cosmology


def _validate(cosmology: Cosmology) -> None:
    orders = [stage.order for stage in cosmology.stages.values()]
    if sorted(orders) != list(range(len(orders))):
        raise ValueError(f"stage orders must be contiguous from 0, got {orders}")
    if set(cosmology.traditions) != {"dao", "buddha", "christ"}:
        raise ValueError("the seed must keep exactly the dao, buddha, christ traditions")
    if set(cosmology.roles) < {"tourist", "owner", "witness"}:
        raise ValueError("the seed must define tourist, owner, and witness roles")
    if not cosmology.refrains:
        raise ValueError("at least one refrain is required")
    if not cosmology.tones:
        raise ValueError("at least one tone is required")
    for tension in cosmology.tensions.values():
        missing = {"dao", "buddha", "christ"} - set(tension.positions)
        if missing:
            raise ValueError(f"tension {tension.id} is missing positions: {sorted(missing)}")
