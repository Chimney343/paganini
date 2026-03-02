# src/score_converter/service.py
from __future__ import annotations

import logging
from pathlib import Path

from score_converter.exceptions import ConfigurationError
from score_converter.models import ConversionResult, PDFConversionResult
from score_converter.ports import MIDIConverter, OMREngine, PDFSplitter

logger = logging.getLogger(__name__)


class ScoreConverterService:
    """Core application service. Framework-agnostic. No heavy imports."""

    def __init__(
        self,
        omr_engine: OMREngine,
        midi_converter: MIDIConverter,
        pdf_splitter: PDFSplitter | None = None,
    ) -> None:
        self._omr = omr_engine
        self._midi = midi_converter
        self._pdf = pdf_splitter

    def convert_image_to_midi(
        self,
        image_path: Path,
        output_dir: Path,
    ) -> ConversionResult:
        """Full pipeline: Image → OMR → MusicXML → MIDI."""
        output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Optical music recognition
        musicxml_path = self._omr.recognize(image_path, output_dir)

        # Step 2: MusicXML → MIDI
        midi_path = output_dir / f"{image_path.stem}.mid"
        actual_midi_path = self._midi.convert(musicxml_path, midi_path)

        return ConversionResult(
            input_image=image_path,
            musicxml_path=musicxml_path,
            midi_path=actual_midi_path,
        )

    def convert_pdf_to_midi(
        self,
        pdf_path: Path,
        output_dir: Path,
    ) -> PDFConversionResult:
        """Full pipeline for a multi-page PDF: split → OMR → MIDI per page."""
        if self._pdf is None:
            raise ConfigurationError(
                "No PDFSplitter configured. "
                "Pass pdf_splitter= when constructing ScoreConverterService."
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        pages_dir = output_dir / "pages"

        image_paths = self._pdf.split(pdf_path, pages_dir)
        logger.info("PDF split into %d page image(s)", len(image_paths))

        results: list[ConversionResult] = []
        for image_path in image_paths:
            logger.info("Processing page: %s", image_path.name)
            result = self.convert_image_to_midi(image_path, output_dir)
            results.append(result)

        return PDFConversionResult(input_pdf=pdf_path, pages=results)
