# src/score_converter/adapters/cli.py
from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from score_converter.settings import AppSettings

app = typer.Typer(
    name="score-converter",
    help="Convert sheet music images to MIDI files.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)
console = Console()
err_console = Console(stderr=True)

# ── Shared state populated by callback ──────────────────────────
state: dict = {"settings": None, "verbose": False}


def version_callback(value: bool) -> None:
    if value:
        from score_converter import __version__

        console.print(f"score-converter {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Enable verbose output.")
    ] = False,
    config: Annotated[
        Path | None, typer.Option("--config", "-c", help="Path to .env file.")
    ] = None,
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            "-V",
            callback=version_callback,
            is_eager=True,
            help="Show version and exit.",
        ),
    ] = None,
) -> None:
    """[bold]score-converter[/] — Sheet music to MIDI."""
    state["verbose"] = verbose
    state["settings"] = (
        AppSettings(_env_file=str(config)) if config else AppSettings()
    )


def _get_settings() -> AppSettings:
    if state["settings"] is None:
        state["settings"] = AppSettings()
    return state["settings"]


def _build_service():
    """Wire real adapters into the core service. Composition root."""
    from score_converter.adapters.music21_converter import Music21MIDIConverter
    from score_converter.adapters.oemer_engine import OemerOMREngine
    from score_converter.adapters.pdf_splitter import PyMuPDFSplitter
    from score_converter.service import ScoreConverterService

    settings = _get_settings()
    return ScoreConverterService(
        omr_engine=OemerOMREngine(
            timeout=settings.omr_timeout,
            without_deskew=settings.omr_without_deskew,
        ),
        midi_converter=Music21MIDIConverter(),
        pdf_splitter=PyMuPDFSplitter(dpi=settings.pdf_dpi),
    )


@app.command()
def convert(
    image: Annotated[
        Path,
        typer.Argument(help="Path to sheet music image (JPG/PNG).", exists=True),
    ],
    output_dir: Annotated[
        Path, typer.Option("--output", "-o", help="Output directory.")
    ] = Path("./output"),
) -> None:
    """Convert a sheet music image to a MIDI file."""
    service = _build_service()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task(
            "Running optical music recognition... (this may take 5-10 minutes on CPU)",
            total=None,
        )
        result = service.convert_image_to_midi(image, output_dir)

    console.print(f"[bold green]✓[/] MusicXML: {result.musicxml_path}")
    console.print(f"[bold green]✓[/] MIDI:     {result.midi_path}")


@app.command()
def pdf(
    pdf_file: Annotated[
        Path,
        typer.Argument(help="Path to PDF sheet music file.", exists=True),
    ],
    output_dir: Annotated[
        Path, typer.Option("--output", "-o", help="Output directory.")
    ] = Path("./output"),
) -> None:
    """Convert a PDF sheet music file to MIDI (one MIDI file per page)."""
    service = _build_service()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task(
            f"Converting {pdf_file.name}… (5-10 min per page on CPU)",
            total=None,
        )
        result = service.convert_pdf_to_midi(pdf_file, output_dir)

    console.print(
        f"[bold green]✓[/] Converted [cyan]{len(result.pages)}[/] page(s) "
        f"from [bold]{pdf_file.name}[/]"
    )
    for page_result in result.pages:
        console.print(f"  [cyan]•[/] {page_result.midi_path}")


@app.command()
def midi(
    musicxml: Annotated[
        Path,
        typer.Argument(help="Path to MusicXML file.", exists=True),
    ],
    output: Annotated[
        Path, typer.Option("--output", "-o", help="Output MIDI path.")
    ] = Path("output.mid"),
) -> None:
    """Convert an existing MusicXML file to MIDI (skips OMR)."""
    from score_converter.adapters.music21_converter import Music21MIDIConverter

    midi_converter = Music21MIDIConverter()
    result = midi_converter.convert(musicxml, output)
    console.print(f"[bold green]✓[/] MIDI written to {result}")


@app.command()
def config() -> None:
    """Show current configuration."""
    from rich.table import Table

    settings = _get_settings()
    table = Table(title="Current Settings", show_header=True)
    table.add_column("Key", style="cyan")
    table.add_column("Value", style="green")
    for key, value in settings.model_dump().items():
        table.add_row(key, str(value))
    console.print(table)


def cli() -> None:
    """Entry point with global error handling."""
    try:
        app()
    except KeyboardInterrupt:
        err_console.print("\n[yellow]Aborted.[/]")
        sys.exit(130)
    except Exception as exc:
        err_console.print(f"[bold red]Error:[/] {exc}")
        sys.exit(1)
