# tests/test_cli.py
from typer.testing import CliRunner

from score_converter.adapters.cli import app

runner = CliRunner()


def test_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "convert" in result.output
    assert "midi" in result.output


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "score-converter" in result.output


def test_config_shows_settings(monkeypatch):
    monkeypatch.setenv("SCORE_OUTPUT_DIR", "/custom/path")
    result = runner.invoke(app, ["config"])
    assert result.exit_code == 0
    assert "custom" in result.output.lower() or "path" in result.output.lower()


def test_convert_missing_file():
    result = runner.invoke(app, ["convert", "/nonexistent/image.png"])
    assert result.exit_code != 0


def test_midi_missing_file():
    result = runner.invoke(app, ["midi", "/nonexistent/score.musicxml"])
    assert result.exit_code != 0


def test_convert_with_mocked_service(sample_image, tmp_path, mocker):
    """Test convert command with mocked service — no heavy dependencies."""
    from score_converter.models import ConversionResult

    mock_result = ConversionResult(
        input_image=sample_image,
        musicxml_path=tmp_path / "score.musicxml",
        midi_path=tmp_path / "score.mid",
    )
    mocker.patch(
        "score_converter.adapters.cli._build_service",
        return_value=mocker.MagicMock(
            convert_image_to_midi=mocker.MagicMock(return_value=mock_result)
        ),
    )

    result = runner.invoke(app, ["convert", str(sample_image), "--output", str(tmp_path)])
    assert result.exit_code == 0
    assert "musicxml" in result.output.lower() or "midi" in result.output.lower()
