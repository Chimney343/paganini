# src/score_converter/models.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConversionResult:
    """Immutable result of the full conversion pipeline."""

    input_image: Path
    musicxml_path: Path
    midi_path: Path


@dataclass(frozen=True)
class PDFConversionResult:
    """Immutable result of a full PDF → MIDI conversion (one entry per page)."""

    input_pdf: Path
    pages: list[ConversionResult]

    @property
    def midi_paths(self) -> list[Path]:
        """Convenience: all MIDI paths in page order."""
        return [p.midi_path for p in self.pages]
