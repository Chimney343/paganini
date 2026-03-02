# tests/test_midi_conversion.py
import pytest


class TestMusic21MIDIConverter:
    def test_converts_valid_musicxml(self, musicxml_file, tmp_path):
        from score_converter.adapters.music21_converter import Music21MIDIConverter

        converter = Music21MIDIConverter()
        midi_path = tmp_path / "output.mid"
        result = converter.convert(musicxml_file, midi_path)

        assert result.exists()
        assert result.stat().st_size > 0
        assert result.read_bytes()[:4] == b"MThd"  # MIDI magic bytes

    def test_convert_to_bytes(self, musicxml_file):
        from score_converter.adapters.music21_converter import Music21MIDIConverter

        converter = Music21MIDIConverter()
        midi_bytes = converter.convert_to_bytes(musicxml_file)

        assert isinstance(midi_bytes, bytes)
        assert midi_bytes[:4] == b"MThd"

    def test_convert_creates_valid_file_size(self, musicxml_file, tmp_path):
        from score_converter.adapters.music21_converter import Music21MIDIConverter

        converter = Music21MIDIConverter()
        midi_path = tmp_path / "output.mid"
        result = converter.convert(musicxml_file, midi_path)

        # MIDI header is 14 bytes minimum; a single note should produce more
        assert result.stat().st_size >= 14

    def test_invalid_musicxml_raises(self, tmp_path):
        from score_converter.adapters.music21_converter import Music21MIDIConverter
        from score_converter.exceptions import ConversionError

        bad_file = tmp_path / "bad.musicxml"
        bad_file.write_text("<not-valid/>", encoding="utf-8")
        converter = Music21MIDIConverter()

        with pytest.raises(ConversionError):
            converter.convert(bad_file, tmp_path / "out.mid")

    def test_nonexistent_file_raises(self, tmp_path):
        from score_converter.adapters.music21_converter import Music21MIDIConverter
        from score_converter.exceptions import ConversionError

        converter = Music21MIDIConverter()
        with pytest.raises(ConversionError):
            converter.convert(tmp_path / "missing.musicxml", tmp_path / "out.mid")
