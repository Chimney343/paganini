# src/score_converter/adapters/filesystem.py
from __future__ import annotations

import shutil
from pathlib import Path

from score_converter.exceptions import InvalidImageError

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


class FilesystemAdapter:
    """Handles file I/O operations for the score converter."""

    def validate_image(self, path: Path) -> Path:
        """Validate that the path is a supported image file."""
        if not path.exists():
            raise InvalidImageError(f"Image file not found: {path}")
        if not path.is_file():
            raise InvalidImageError(f"Path is not a file: {path}")
        if path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
            raise InvalidImageError(
                f"Unsupported image format '{path.suffix}'. "
                f"Supported: {', '.join(sorted(SUPPORTED_IMAGE_EXTENSIONS))}"
            )
        return path

    def ensure_output_dir(self, output_dir: Path) -> Path:
        """Create output directory if it doesn't exist."""
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir

    def copy_file(self, src: Path, dst: Path) -> Path:
        """Copy a file to a destination path."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return dst
