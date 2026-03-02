# src/score_converter/settings.py
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Application configuration. Reads from env vars prefixed SCORE_."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="SCORE_",
        case_sensitive=False,
    )

    output_dir: Path = Path("./output")
    log_level: str = "INFO"
    omr_timeout: int = 600  # seconds
    omr_without_deskew: bool = True
    use_tf: bool = False  # use TensorFlow backend for oemer
    pdf_dpi: int = 216  # rasterisation resolution for PDF pages (3× 72 dpi base)
