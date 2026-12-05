"""CLI: thin glue over Typer + Rich.

The command surface is intentionally small:

    mythos generate   # full quality-diversity loop
    mythos compose    # one shelf, many candidates
    mythos babel      # inspect a shelf brief
    mythos critique   # score an existing poem
    mythos archive    # inspect the saved elite shelf
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .archive import Archive
from .babel import Coordinate, coordinate_for
from .brief import LENSES, compile_brief
from .critic import WEIGHTS, critique
from .generate import compose as run_compose, generate as run_generate
from .llm import LLMError, OpenAICompatibleClient, revise
from .model import Poem, poem_from_text
from .seed import DEFAULT_SEED, load

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Compile a cosmology into constrained poetry.",
)
console = Console()

COMPONENT_LABELS = {
    "emotional_resonance": "emotional resonance",
    "imagery": "imagery / originality",
    "musicality": "musicality",
    "coherence": "philosophical coherence",
    "economy": "economy",
}


def _load(seed_file: Path):
    if not Path(seed_file).exists():
        console.print(f"[red]seed file not found:[/] {seed_file}")
        raise typer.Exit(1)
    return load(seed_file)


def _load_bank(path: Path | None):
    if path is None:
        return None
    if not Path(path).exists():
        console.print(f"[red]line bank not found:[/] {path}")
        raise typer.Exit(1)
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        console.print(f"[red]line bank is not valid JSON:[/] {error}")
        raise typer.Exit(1) from error
    if not isinstance(data, list):
        console.print("[red]line bank must be a JSON list of line objects[/]")
        raise typer.Exit(1)
    for index, row in enumerate(data):
        if not isinstance(row, dict) or not {"text", "stage", "rhyme"} <= set(row):
            console.print(
                f"[red]line bank entry {index} must contain text, stage, and rhyme[/]"
            )
            raise typer.Exit(1)
    return data


def _validate(cosmology, lens: str | None, tone: str | None, voice: str | None) -> None:
    if lens and lens not in LENSES:
        raise typer.BadParameter(f"lens must be one of {', '.join(LENSES)}")
    if tone and tone not in cosmology.tones:
        raise typer.BadParameter(f"tone must be one of {', '.join(sorted(cosmology.tones))}")
    if voice and voice not in cosmology.roles:
        raise typer.BadParameter(f"voice must be one of {', '.join(sorted(cosmology.roles))}")


def _brief_line(brief) -> str:
    return (
        f"shelf {brief.shelf.label}  ·  lens=[bold]{brief.lens}[/]  ·  "
        f"tone={brief.tone}  ·  voice={brief.voice}"
    )


def _print_poem(poem: Poem, brief) -> None:
    title = f"{brief.lens} · {brief.tone} · {brief.voice} · {brief.shelf.label}"
    console.print(Panel(poem.text, title=title, border_style="cyan", padding=(1, 2)))


def _print_critique(report) -> None:
    table = Table(
        title=f"Critic  {report.total:.1f}/100",
        title_style="bold",
        show_header=True,
        header_style="dim",
        expand=False,
    )
    table.add_column("component")
    table.add_column("score", justify="right")
    table.add_column("weight", justify="right")
    table.add_column("", min_width=20)
    for key, weight in WEIGHTS.items():
        value = report.components[key]
        colour = "green" if value >= 0.75 else "yellow" if value >= 0.55 else "red"
        table.add_row(
            COMPONENT_LABELS[key],
            f"{value:.2f}",
            f"{weight:.0%}",
            Text("█" * int(round(value * 20)), style=colour),
        )
    console.print(table)

    weakest = report.weakest_line
    console.print(
        f"\n[bold red]Weakest line {weakest['line']}:[/] “{weakest['text']}”"
    )
    for reason in weakest.get("reasons") or ["it carries no image and no turn"]:
        console.print(f"  [dim]·[/] {reason}")

    console.print("\n[bold]Demands[/]")
    for demand in report.demands:
        console.print(f"  [yellow]→[/] {demand}")

    if report.penalties:
        console.print("\n[bold]Penalties[/]")
        for penalty in report.penalties:
            console.print(
                f"  [red]−{float(penalty['amount']):.2f}[/] {penalty['reason']}: "
                f"[dim]{penalty['detail']}[/]"
            )
    if report.notes:
        console.print("\n[bold]Notes[/]")
        for note in report.notes:
            console.print(f"  [green]·[/] {note}")


def _print_archive(archive: Archive, top: int = 5) -> None:
    summary = archive.summary()
    console.print(
        f"\n[bold]Archive[/]  {summary['cells_filled']}/{summary['capacity']} cells "
        f"({summary['coverage']:.0%})  ·  qd_score={summary['qd_score']}  ·  "
        f"best={summary['best_score']}  ·  [dim]{summary['backend']}[/]"
    )
    if top <= 0 or not archive.cells:
        return
    table = Table(show_header=True, header_style="dim", expand=False)
    table.add_column("score", justify="right")
    table.add_column("lens")
    table.add_column("tone")
    table.add_column("voice")
    table.add_column("shelf")
    table.add_column("first line", overflow="fold")
    for entry in archive.top(top):
        first = entry["text"].splitlines()[0] if entry["text"] else ""
        table.add_row(
            f"{float(entry['score']):.1f}",
            entry["lens"],
            entry["tone"],
            entry["voice"],
            entry["shelf"],
            first,
        )
    console.print(table)


@app.command()
def generate(
    seed: str = typer.Option("42", help="shelf seed (string or int)"),
    iterations: int = typer.Option(24, min=1, help="shelves to visit"),
    candidates: int = typer.Option(6, min=1, help="drafts per shelf"),
    lens: str | None = typer.Option(None, help="dao, buddha, christ, or tension"),
    tone: str | None = typer.Option(None, help="plain, hymn, or oracle"),
    voice: str | None = typer.Option(None, help="a voice role defined by the seed"),
    archive: Path = typer.Option(Path("out/archive.json"), "--archive"),
    no_save: bool = typer.Option(False, "--no-save"),
    fresh: bool = typer.Option(False, "--fresh", help="ignore an existing archive"),
    top: int = typer.Option(5, "--top", min=0),
    seed_file: Path = typer.Option(DEFAULT_SEED, "--seed-file"),
    bank: Path | None = typer.Option(None, "--bank", help="JSON line bank for alternate cosmologies"),
    json_output: bool = typer.Option(False, "--json"),
    llm_model: str | None = typer.Option(None, help="optional local LLM revision model"),
    llm_base_url: str = typer.Option("http://127.0.0.1:11434/v1", "--llm-base-url"),
    llm_timeout: float = typer.Option(120.0, "--llm-timeout"),
    allow_remote: bool = typer.Option(False, "--allow-remote"),
) -> None:
    """Run the quality-diversity loop and keep the best poem per niche."""
    cosmology = _load(seed_file)
    _validate(cosmology, lens, tone, voice)
    line_bank = _load_bank(bank)
    existing = None
    if not fresh and Path(archive).exists():
        existing = Archive.load(archive)

    result = run_generate(
        cosmology,
        seed=seed,
        iterations=iterations,
        candidates=candidates,
        lens=lens,
        tone=tone,
        voice=voice,
        archive=existing,
        bank=line_bank,
    )

    if llm_model:
        try:
            client = OpenAICompatibleClient(
                base_url=llm_base_url,
                model=llm_model,
                timeout=llm_timeout,
                allow_remote=allow_remote,
            )
            with console.status("asking the local model to revise..."):
                revised = revise(
                    client, result.best_brief, result.best_poem, result.best_critique
                )
                revised_report = critique(cosmology, revised)
        except LLMError as error:
            console.print(f"[red]llm error:[/] {error}")
            raise typer.Exit(2) from error
        result.archive.offer(revised, revised_report)
        console.print(
            f"[dim]LLM revision {revised_report.total:.1f}/100 "
            f"(deterministic best {result.best_critique.total:.1f}/100)[/]"
        )
        if revised_report.total > result.best_critique.total:
            result.best_poem = revised
            result.best_critique = revised_report

    if not no_save:
        result.archive.save(archive)

    if json_output:
        typer.echo(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        raise typer.Exit(0)

    _print_poem(result.best_poem, result.best_brief)
    _print_critique(result.best_critique)
    console.print(
        f"\n[dim]evaluated {result.evaluated} drafts · improved {result.improved} cells[/]"
    )
    _print_archive(result.archive, top)


@app.command()
def compose(
    seed: str = typer.Option("42", help="shelf seed"),
    candidates: int = typer.Option(16, min=1),
    lens: str | None = typer.Option(None),
    tone: str | None = typer.Option(None),
    voice: str | None = typer.Option(None),
    seed_file: Path = typer.Option(DEFAULT_SEED, "--seed-file"),
    bank: Path | None = typer.Option(None, "--bank", help="JSON line bank for alternate cosmologies"),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    """Compose one shelf with many candidates and print the winner."""
    cosmology = _load(seed_file)
    _validate(cosmology, lens, tone, voice)
    line_bank = _load_bank(bank)
    result = run_compose(
        cosmology,
        seed=seed,
        lens=lens,
        tone=tone,
        voice=voice,
        candidates=candidates,
        bank=line_bank,
    )
    if json_output:
        typer.echo(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        raise typer.Exit(0)
    _print_poem(result.best_poem, result.best_brief)
    _print_critique(result.best_critique)


@app.command()
def babel(
    seed: str = typer.Option("42", help="seed to hash into a shelf"),
    label: str | None = typer.Option(None, help="explicit shelf label"),
    lens: str | None = typer.Option(None),
    tone: str | None = typer.Option(None),
    voice: str | None = typer.Option(None),
    seed_file: Path = typer.Option(DEFAULT_SEED, "--seed-file"),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    """Show the brief that a shelf coordinate compiles to."""
    cosmology = _load(seed_file)
    _validate(cosmology, lens, tone, voice)
    coordinate = Coordinate.from_label(label) if label else coordinate_for(seed)
    brief = compile_brief(
        cosmology, coordinate, lens=lens, tone=tone, voice=voice
    )
    if json_output:
        typer.echo(json.dumps(brief.to_dict(), indent=2, ensure_ascii=False))
        raise typer.Exit(0)
    console.print(_brief_line(brief))
    console.print(f"refrain: [italic]{brief.refrain}[/]")
    console.print(f"images: {', '.join(brief.chosen_images)}")
    console.print(Panel(brief.instruction, title="brief", border_style="blue"))


@app.command("critique")
def critique_poem(
    file: Path | None = typer.Option(None, "--file", exists=True),
    text: str | None = typer.Option(None, "--text"),
    seed: str = typer.Option("42"),
    lens: str | None = typer.Option(None),
    tone: str | None = typer.Option(None),
    voice: str | None = typer.Option(None),
    seed_file: Path = typer.Option(DEFAULT_SEED, "--seed-file"),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    """Critique an existing poem (file, --text, or stdin)."""
    cosmology = _load(seed_file)
    _validate(cosmology, lens, tone, voice)
    if file:
        body = Path(file).read_text(encoding="utf-8")
    elif text:
        body = text
    else:
        body = sys.stdin.read()
    brief = compile_brief(cosmology, coordinate_for(seed), lens=lens, tone=tone, voice=voice)
    poem = poem_from_text(brief, body)
    report = critique(cosmology, poem)
    if json_output:
        typer.echo(
            json.dumps(
                {"poem": poem.to_dict(), "critique": report.to_dict()},
                indent=2,
                ensure_ascii=False,
            )
        )
        raise typer.Exit(0)
    console.print(Panel(poem.text, border_style="cyan"))
    _print_critique(report)


@app.command()
def archive(
    path: Path = typer.Option(Path("out/archive.json"), "--path"),
    top: int = typer.Option(5, "--top", min=0),
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    """Inspect a saved quality-diversity archive."""
    if not Path(path).exists():
        console.print(f"[red]no archive at[/] {path}")
        raise typer.Exit(1)
    saved = Archive.load(path)
    if json_output:
        typer.echo(json.dumps(saved.to_dict(), indent=2, ensure_ascii=False))
        raise typer.Exit(0)
    _print_archive(saved, top)
    for entry in saved.top(top):
        console.print(Panel(entry["text"], title=f"{entry['lens']} · {entry['tone']} · {entry['voice']}", border_style="dim"))


def main() -> None:
    app()


if __name__ == "__main__":
    main()
