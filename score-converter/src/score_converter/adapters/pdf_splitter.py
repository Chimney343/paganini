# src/score_converter/adapters/pdf_splitter.py
from __future__ import annotations

import logging
from pathlib import Path

from score_converter.exceptions import PDFError

logger = logging.getLogger(__name__)


class PyMuPDFSplitter:
    """Adapter: rasterises each PDF page to a PNG using PyMuPDF (fitz).

    The zoom factor is derived from the requested DPI relative to PyMuPDF's
    internal 72 dpi base.  216 dpi (zoom=3) is a safe default for oemer.
    """

    def __init__(self, dpi: int = 216) -> None:
        self._zoom = dpi / 72

    def split(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        """Rasterise *pdf_path* and write one PNG per page into *output_dir*.

        Returns the list of image paths in page order.
        """
        try:
            import fitz  # type: ignore[import]  # PyMuPDF
        except ImportError as exc:
            raise PDFError(
                "PyMuPDF is required for PDF support. "
                "Install it with: pip install pymupdf"
            ) from exc

        output_dir.mkdir(parents=True, exist_ok=True)
        mat = fitz.Matrix(self._zoom, self._zoom)
        pages: list[Path] = []

        doc = fitz.open(str(pdf_path))
        try:
            total = len(doc)
            logger.info("Splitting %s (%d page(s)) at zoom %.2f×", pdf_path.name, total, self._zoom)
            for i, page in enumerate(doc):
                pix = page.get_pixmap(matrix=mat)
                out_path = output_dir / f"{pdf_path.stem}_page_{i + 1:03}.png"
                pix.save(str(out_path))
                logger.debug("Page %d/%d → %s", i + 1, total, out_path.name)
                pages.append(out_path)
        finally:
            doc.close()

        return pages
