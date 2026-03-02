# src/score_converter/adapters/music21_converter.py
from __future__ import annotations

import logging
from pathlib import Path

from score_converter.exceptions import ConversionError

logger = logging.getLogger(__name__)


class Music21MIDIConverter:
    """Adapter: converts MusicXML to MIDI using music21."""

    def convert(self, musicxml_path: Path, output_path: Path) -> Path:
        """Convert a MusicXML file to MIDI. Returns path to .mid file."""
        logger.info("Converting %s → MIDI", musicxml_path.name)
        try:
            from music21 import converter  # lazy import: music21 takes 2-3s to load

            score = converter.parse(str(musicxml_path))
            result_path = score.write("midi", fp=str(output_path))
            logger.info("MIDI written to %s", result_path)
            return Path(result_path)
        except Exception as exc:
            raise ConversionError(f"MusicXML→MIDI failed: {exc}") from exc

    def convert_to_bytes(self, musicxml_path: Path) -> bytes:
        """Convert MusicXML to MIDI and return raw bytes (for API responses)."""
        try:
            from music21 import converter  # lazy import
            from music21.midi import translate

            score = converter.parse(str(musicxml_path))
            mf = translate.streamToMidiFile(score)
            return mf.writestr()
        except Exception as exc:
            raise ConversionError(f"MusicXML→MIDI bytes failed: {exc}") from exc
