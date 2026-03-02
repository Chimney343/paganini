# src/score_converter/exceptions.py


class ScoreConverterError(Exception):
    """Base exception for score-converter."""


class OMRError(ScoreConverterError):
    """Optical music recognition failed."""


class ConversionError(ScoreConverterError):
    """MusicXML → MIDI conversion failed."""


class InvalidImageError(ScoreConverterError):
    """Input image is invalid or unsupported format."""


class PDFError(ScoreConverterError):
    """PDF splitting or rasterisation failed."""


class ConfigurationError(ScoreConverterError):
    """Service is missing a required adapter (misconfigured composition root)."""
