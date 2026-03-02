# tests/conftest.py
from __future__ import annotations

import shutil
from pathlib import Path
from unittest.mock import MagicMock

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"
GOLDEN_DIR = Path(__file__).parent / "golden_masters"


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        help="Regenerate golden master reference files",
    )


@pytest.fixture
def update_golden(request) -> bool:
    return request.config.getoption("--update-golden")


@pytest.fixture
def sample_image(tmp_path) -> Path:
    src = FIXTURES_DIR / "sample_score.png"
    dst = tmp_path / "sample_score.png"
    if src.exists():
        shutil.copy(src, dst)
    else:
        dst.touch()  # empty placeholder for unit tests
    return dst


@pytest.fixture
def output_dir(tmp_path) -> Path:
    d = tmp_path / "output"
    d.mkdir()
    return d


@pytest.fixture
def musicxml_file(tmp_path) -> Path:
    content = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE score-partwise PUBLIC
    "-//Recordare//DTD MusicXML 4.0 Partwise//EN"
    "http://www.musicxml.org/dtds/partwise.dtd">
<score-partwise version="4.0">
  <part-list>
    <score-part id="P1"><part-name>Music</part-name></score-part>
  </part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>1</divisions>
        <time><beats>4</beats><beat-type>4</beat-type></time>
      </attributes>
      <note>
        <pitch><step>C</step><octave>4</octave></pitch>
        <duration>4</duration><type>whole</type>
      </note>
    </measure>
  </part>
</score-partwise>"""
    p = tmp_path / "test.musicxml"
    p.write_text(content, encoding="utf-8")
    return p


@pytest.fixture
def mock_omr_engine() -> MagicMock:
    """Mock OMR engine that returns a path to a pre-made MusicXML file."""
    engine = MagicMock()

    def fake_recognize(image_path: Path, output_dir: Path) -> Path:
        golden = GOLDEN_DIR / "sample_score.musicxml"
        dest = output_dir / f"{image_path.stem}.musicxml"
        if golden.exists():
            shutil.copy(golden, dest)
        else:
            dest.write_text("<score-partwise/>", encoding="utf-8")
        return dest

    engine.recognize.side_effect = fake_recognize
    return engine


@pytest.fixture
def mock_midi_converter() -> MagicMock:
    converter = MagicMock()
    converter.convert.side_effect = lambda xml, out: out
    converter.convert_to_bytes.return_value = b"MThd" + b"\x00" * 100
    return converter


@pytest.fixture
def assert_golden(update_golden):
    """Compare result against golden master, or update it."""

    def _assert(result: str, name: str):
        path = GOLDEN_DIR / name
        if update_golden:
            GOLDEN_DIR.mkdir(exist_ok=True)
            path.write_text(result, encoding="utf-8")
            pytest.skip(f"Updated golden master: {name}")
        assert path.exists(), (
            f"Golden master {name} not found. Run with --update-golden"
        )
        expected = path.read_text(encoding="utf-8")
        assert result == expected, f"Output differs from golden master {name}"

    return _assert
