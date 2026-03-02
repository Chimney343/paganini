# tests/test_omr_golden.py
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"

pytestmark = pytest.mark.slow  # skip in local dev, run in CI


class TestOMRGoldenMaster:
    def test_omr_output_matches_golden(self, output_dir, assert_golden):
        """Full OMR run: compare MusicXML output to golden master.

        This test takes 5-10 minutes on CPU-only hardware.
        Run with: pytest --update-golden -m slow   (first time)
        Then:     pytest -m slow                   (regression check)
        """
        fixture = FIXTURES_DIR / "sample_score.png"
        if not fixture.exists():
            pytest.skip("sample_score.png fixture not present")

        from score_converter.adapters.oemer_engine import OemerOMREngine

        engine = OemerOMREngine()
        result_path = engine.recognize(fixture, output_dir)
        result_content = result_path.read_text(encoding="utf-8")
        assert_golden(result_content, "sample_score.musicxml")

    def test_omr_output_is_valid_xml(self, output_dir):
        """Verify oemer output is parseable XML."""
        import xml.etree.ElementTree as ET

        fixture = FIXTURES_DIR / "sample_score.png"
        if not fixture.exists():
            pytest.skip("sample_score.png fixture not present")

        from score_converter.adapters.oemer_engine import OemerOMREngine

        engine = OemerOMREngine()
        result_path = engine.recognize(fixture, output_dir)
        # Should not raise
        tree = ET.parse(result_path)
        root = tree.getroot()
        assert "score" in root.tag.lower()
