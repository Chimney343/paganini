# tests/test_service.py
import pytest

from score_converter.service import ScoreConverterService


class TestScoreConverterService:
    def test_convert_calls_omr_then_midi(
        self, mock_omr_engine, mock_midi_converter, sample_image, output_dir
    ):
        service = ScoreConverterService(
            omr_engine=mock_omr_engine,
            midi_converter=mock_midi_converter,
        )
        result = service.convert_image_to_midi(sample_image, output_dir)

        mock_omr_engine.recognize.assert_called_once_with(sample_image, output_dir)
        mock_midi_converter.convert.assert_called_once()
        assert result.midi_path.suffix == ".mid"

    def test_result_contains_all_paths(
        self, mock_omr_engine, mock_midi_converter, sample_image, output_dir
    ):
        service = ScoreConverterService(
            omr_engine=mock_omr_engine,
            midi_converter=mock_midi_converter,
        )
        result = service.convert_image_to_midi(sample_image, output_dir)

        assert result.input_image == sample_image
        assert result.musicxml_path is not None
        assert result.midi_path is not None

    def test_omr_failure_propagates(
        self, mock_omr_engine, mock_midi_converter, sample_image, output_dir
    ):
        from score_converter.exceptions import OMRError

        mock_omr_engine.recognize.side_effect = OMRError("model crashed")
        service = ScoreConverterService(
            omr_engine=mock_omr_engine,
            midi_converter=mock_midi_converter,
        )
        with pytest.raises(OMRError, match="model crashed"):
            service.convert_image_to_midi(sample_image, output_dir)

        mock_midi_converter.convert.assert_not_called()

    def test_midi_failure_propagates(
        self, mock_omr_engine, mock_midi_converter, sample_image, output_dir
    ):
        from score_converter.exceptions import ConversionError

        mock_midi_converter.convert.side_effect = ConversionError("conversion failed")
        service = ScoreConverterService(
            omr_engine=mock_omr_engine,
            midi_converter=mock_midi_converter,
        )
        with pytest.raises(ConversionError, match="conversion failed"):
            service.convert_image_to_midi(sample_image, output_dir)

    def test_creates_output_dir_if_missing(
        self, mock_omr_engine, mock_midi_converter, sample_image, tmp_path
    ):
        new_dir = tmp_path / "new" / "nested" / "output"
        assert not new_dir.exists()

        service = ScoreConverterService(
            omr_engine=mock_omr_engine,
            midi_converter=mock_midi_converter,
        )
        service.convert_image_to_midi(sample_image, new_dir)
        assert new_dir.exists()
