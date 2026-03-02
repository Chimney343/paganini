# src/score_converter/ports.py
from __future__ import annotations

from pathlib import Path
from typing import Protocol


class OMREngine(Protocol):
    """Port: performs optical music recognition on a sheet music image."""

    def recognize(self, image_path: Path, output_dir: Path) -> Path:
        """Return path to generated MusicXML file."""
        ...


class MIDIConverter(Protocol):
    """Port: converts MusicXML to MIDI."""

    def convert(self, musicxml_path: Path, output_path: Path) -> Path:
        """Return path to generated MIDI file."""
        ...

    def convert_to_bytes(self, musicxml_path: Path) -> bytes:
        """Return MIDI file as bytes."""
        ...


class PDFSplitter(Protocol):
    """Port: splits a PDF into per-page images."""

    def split(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        """Return a list of image paths, one per page, in page order."""
        ...
