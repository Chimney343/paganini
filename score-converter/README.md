# Score Converter

Convert photographs of printed sheet music into playable MIDI files.

## Pipeline

1. **Image preprocessing** — validate and prepare the input image
2. **Optical Music Recognition (OMR)** — extract musical notation via [oemer](https://github.com/BreezeWhite/oemer)
3. **MIDI export** — convert the resulting MusicXML to MIDI via [music21](https://web.mit.edu/music21/)

## Installation

```bash
pip install poetry
poetry install
```

> **Note:** On first run, oemer downloads ~100 MB of model checkpoints. Processing time on CPU is 5–10 minutes per image.

## Usage

```bash
# Full pipeline: image → MusicXML → MIDI
score-converter convert photo.jpg --output ./results

# MusicXML → MIDI only (skip OMR)
score-converter midi existing.musicxml --output song.mid

# Show current configuration
score-converter config

# Verbose mode
score-converter --verbose convert scan.png
```

## Configuration

Copy `.env.example` to `.env` and adjust as needed. All settings can also be
provided as environment variables prefixed with `SCORE_`.

## Development

```bash
# Run fast tests (no ML deps)
poetry run pytest

# Run all tests including slow OMR tests
poetry run pytest -m slow

# Update golden master snapshots
poetry run pytest --update-golden -m slow

# Lint
poetry run ruff check src tests
```

## Architecture

Hexagonal (ports/adapters) design:

- `service.py` — framework-agnostic core service
- `pipeline.py` — multi-stage pipeline runner
- `ports.py` — Protocol interfaces (OMREngine, MIDIConverter)
- `adapters/cli.py` — Typer CLI driving adapter
- `adapters/api.py` — FastAPI REST adapter (future)
- `adapters/oemer_engine.py` — OMR adapter wrapping oemer subprocess
- `adapters/music21_converter.py` — MusicXML→MIDI adapter via music21
