# src/score_converter/adapters/oemer_engine.py
from __future__ import annotations

import logging
import subprocess
from pathlib import Path

from score_converter.exceptions import OMRError

logger = logging.getLogger(__name__)


class OemerOMREngine:
    """Adapter: wraps oemer CLI for optical music recognition."""

    def __init__(self, timeout: int = 600, without_deskew: bool = True) -> None:
        self._timeout = timeout
        self._without_deskew = without_deskew

    def recognize(self, image_path: Path, output_dir: Path) -> Path:
        """Run oemer on an image. Returns path to generated .musicxml file."""
        logger.info("Starting OMR on %s", image_path.name)
        cmd = [
            "oemer",
            "-o", str(output_dir),
        ]
        if self._without_deskew:
            cmd.append("--without-deskew")  # safer on already-clean images
        cmd.append(str(image_path))

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                timeout=self._timeout,
            )
            logger.debug("oemer stdout: %s", result.stdout)
        except subprocess.CalledProcessError as exc:
            raise OMRError(f"oemer failed: {exc.stderr}") from exc
        except subprocess.TimeoutExpired as exc:
            raise OMRError(f"oemer timed out after {self._timeout} seconds") from exc

        musicxml_path = output_dir / f"{image_path.stem}.musicxml"
        if not musicxml_path.exists():
            raise OMRError(f"Expected output not found: {musicxml_path}")

        logger.info("OMR complete: %s", musicxml_path)
        return musicxml_path
