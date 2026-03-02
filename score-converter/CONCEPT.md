# Score Converter — Concept

## What it does

Takes a photograph of printed sheet music and produces a playable MIDI file.

---

## Layer 1 — Data formats

Three data representations flow through the pipeline, each more abstract than the last:

- **Image** (`.jpg` / `.png`) — a raw pixel grid of a sheet music page
- **MusicXML** — a structured XML description of musical notation: pitches, durations, measures, time signatures, instruments
- **MIDI** — a sequence of timestamped events (note-on, note-off, tempo) that any synthesiser can play

The conversion direction is always:

```
Image  →  MusicXML  →  MIDI
```

---

## Layer 2 — Processing engines

Two independent libraries perform the actual transformations:

**oemer** (Image → MusicXML)
Optical Music Recognition (OMR). Runs two UNet neural networks to segment the image into staff lines, note heads, and symbols, then applies SVM classifiers to produce a MusicXML score. Compute-heavy: 5–10 minutes per image on CPU. Invoked as a subprocess to isolate its heavy ML dependencies (onnxruntime, OpenCV, scikit-learn).

**music21** (MusicXML → MIDI)
A pure-Python music analysis toolkit from MIT. Parses the MusicXML and writes out a standard MIDI file. Fast, no external system dependencies, runs in-process.

---

## Layer 3 — Ports (abstractions)

The two engines are hidden behind `Protocol` interfaces defined in `ports.py`:

```
OMREngine       .recognize(image, output_dir) → Path
MIDIConverter   .convert(musicxml, output)    → Path
                .convert_to_bytes(musicxml)   → bytes
```

Any class with matching method signatures satisfies the protocol. This means the core logic never imports oemer or music21 directly — it only depends on these two-method shapes.

---

## Layer 4 — Core service

`ScoreConverterService` orchestrates the pipeline using whatever engines are injected at construction time:

```
service = ScoreConverterService(omr_engine=..., midi_converter=...)
result  = service.convert_image_to_midi(image_path, output_dir)
```

No framework code, no file I/O beyond path handling, no knowledge of CLI or HTTP. Fully testable with lightweight mocks; oemer and music21 never need to be installed to test the core logic.

---

## Layer 5 — Adapters (entry points)

Thin wrappers that wire real implementations to the core service:

| Adapter | Role |
|---|---|
| `OemerOMREngine` | Calls `oemer` CLI via subprocess |
| `Music21MIDIConverter` | Calls `music21` in-process |
| `cli.py` (typer) | Exposes `convert`, `midi`, `config` terminal commands |
| `api.py` (FastAPI) | Exposes `POST /convert` for REST clients (future) |

The CLI and API share identical service and adapter code — only the driving adapter differs.

---

## Summary

```
┌─────────────────────────────────────────┐
│  CLI (typer)     │  REST API (FastAPI)  │  ← driving adapters
├─────────────────────────────────────────┤
│         ScoreConverterService           │  ← core (no deps)
├──────────────────┬──────────────────────┤
│  OemerOMREngine  │  Music21MIDIConverter│  ← driven adapters
├──────────────────┼──────────────────────┤
│  oemer + onnx    │  music21             │  ← third-party engines
└──────────────────┴──────────────────────┘
```

The decisive architectural choice is the **adapter boundary around oemer**: it keeps 200+ MB of ML dependencies behind a subprocess call, allows the OMR engine to be swapped (e.g. for homr) without touching any other code, and keeps the test suite fast.
