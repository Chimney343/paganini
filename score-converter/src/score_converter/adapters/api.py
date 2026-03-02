# src/score_converter/adapters/api.py
# Future REST API adapter — requires: pip install fastapi uvicorn python-multipart
from __future__ import annotations

import tempfile
from pathlib import Path

from score_converter.adapters.music21_converter import Music21MIDIConverter
from score_converter.adapters.oemer_engine import OemerOMREngine
from score_converter.service import ScoreConverterService


def _build_service() -> ScoreConverterService:
    return ScoreConverterService(
        omr_engine=OemerOMREngine(),
        midi_converter=Music21MIDIConverter(),
    )


try:
    from typing import Annotated

    from fastapi import FastAPI, File, Response, UploadFile

    app = FastAPI(title="Score Converter API")

    @app.post("/convert", response_class=Response)
    async def convert_image(file: Annotated[UploadFile, File()]) -> Response:
        """Convert uploaded sheet music image to MIDI. Returns audio/midi bytes."""
        service = _build_service()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            image_path = tmp / (file.filename or "upload.png")
            image_path.write_bytes(await file.read())
            result = service.convert_image_to_midi(image_path, tmp)
            midi_bytes = result.midi_path.read_bytes()
        return Response(content=midi_bytes, media_type="audio/midi")

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

except ImportError:
    def app(*args, **kwargs):  # type: ignore[misc]
        raise ImportError(
            "FastAPI is required to run the REST API adapter. "
            "Install it with: pip install fastapi uvicorn python-multipart"
        ) from None
