# src/score_converter/pipeline.py
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

logger = logging.getLogger(__name__)


@dataclass
class PipelineContext:
    """Mutable context passed through pipeline steps."""

    input_image: Path
    output_dir: Path
    musicxml_path: Path | None = None
    midi_path: Path | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def failed(self) -> bool:
        return len(self.errors) > 0


class PipelineStep(Protocol):
    def __call__(self, ctx: PipelineContext) -> PipelineContext: ...


class Pipeline:
    """Chains steps sequentially. Immutable — pipe() returns a new Pipeline."""

    def __init__(self, steps: tuple[PipelineStep, ...] = ()) -> None:
        self._steps = steps

    def pipe(self, step: PipelineStep) -> Pipeline:
        return Pipeline((*self._steps, step))

    def run(self, ctx: PipelineContext) -> PipelineContext:
        for step in self._steps:
            if ctx.failed:
                logger.warning("Skipping %s due to prior errors", type(step).__name__)
                break
            ctx = step(ctx)
        return ctx
