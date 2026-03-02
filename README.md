# Paganini

A collection of tools for working with sheet music — scanning, recognising, and converting printed scores into playable digital formats.

## Projects

| Project | Description |
|---|---|
| [score-converter](score-converter/) | Convert photographs or PDFs of printed sheet music into MIDI files via optical music recognition |

## Quick start

```bash
# Clone and enter the repo
git clone git@github.com:Chimney343/paganini.git
cd paganini

# Set up the Python environment (requires Python 3.11+)
pip install poetry
cd score-converter
poetry install
```

### Convert an image to MIDI

```bash
# Full pipeline: image → MusicXML → MIDI
score-converter convert photo.jpg --output ./results

# Convert a multi-page PDF
score-converter convert score.pdf --output ./results

# MusicXML → MIDI only (skip OMR)
score-converter midi existing.musicxml --output song.mid
```

> **Note:** On first run, oemer downloads ~100 MB of model checkpoints.
> OMR processing takes 5–10 minutes per page on CPU.

### Configuration

All settings can be provided as environment variables prefixed with `SCORE_`, or placed in a `.env` file. See the score-converter [README](score-converter/README.md) for details.

| Variable | Default | Description |
|---|---|---|
| `SCORE_OUTPUT_DIR` | `./output` | Default output directory |
| `SCORE_LOG_LEVEL` | `INFO` | Logging verbosity |
| `SCORE_OMR_TIMEOUT` | `600` | OMR subprocess timeout (seconds) |
| `SCORE_OMR_WITHOUT_DESKEW` | `true` | Skip deskew preprocessing |
| `SCORE_PDF_DPI` | `216` | PDF rasterisation resolution |

## Development

```bash
cd score-converter

# Run fast unit tests (no ML dependencies required)
poetry run pytest

# Run all tests including slow OMR integration tests
poetry run pytest -m slow

# Lint
poetry run ruff check src tests
```

## Architecture

The score-converter follows a hexagonal (ports & adapters) design. The core service is framework-agnostic and hides ML dependencies behind protocol interfaces, making it easy to swap engines or add new entry points.

```
┌─────────────────────────────────────────┐
│  CLI (typer)     │  REST API (FastAPI)  │  ← driving adapters
├─────────────────────────────────────────┤
│         ScoreConverterService           │  ← core (no heavy deps)
├──────────────────┬──────────────────────┤
│  OemerOMREngine  │ Music21MIDIConverter │  ← driven adapters
├──────────────────┼──────────────────────┤
│  oemer + ONNX    │  music21             │  ← third-party engines
└──────────────────┴──────────────────────┘
```

See [score-converter/CONCEPT.md](score-converter/CONCEPT.md) for the full architectural rationale.

## License

Private — all rights reserved.
