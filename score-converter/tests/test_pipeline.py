# tests/test_pipeline.py
from score_converter.pipeline import Pipeline, PipelineContext


def make_ctx(tmp_path) -> PipelineContext:
    return PipelineContext(
        input_image=tmp_path / "test.png",
        output_dir=tmp_path / "output",
    )


class TestPipelineContext:
    def test_failed_when_no_errors(self, tmp_path):
        ctx = make_ctx(tmp_path)
        assert not ctx.failed

    def test_failed_when_errors_present(self, tmp_path):
        ctx = make_ctx(tmp_path)
        ctx.errors.append("something went wrong")
        assert ctx.failed


class TestPipeline:
    def test_empty_pipeline_returns_context(self, tmp_path):
        ctx = make_ctx(tmp_path)
        result = Pipeline().run(ctx)
        assert result is ctx

    def test_pipe_returns_new_pipeline(self):
        p1 = Pipeline()
        p2 = p1.pipe(lambda ctx: ctx)
        assert p1 is not p2

    def test_steps_executed_in_order(self, tmp_path):
        order = []

        def step_a(ctx):
            order.append("a")
            return ctx

        def step_b(ctx):
            order.append("b")
            return ctx

        Pipeline().pipe(step_a).pipe(step_b).run(make_ctx(tmp_path))
        assert order == ["a", "b"]

    def test_skips_remaining_steps_on_error(self, tmp_path):
        executed = []

        def failing_step(ctx):
            ctx.errors.append("fail")
            return ctx

        def should_not_run(ctx):
            executed.append("ran")
            return ctx

        Pipeline().pipe(failing_step).pipe(should_not_run).run(make_ctx(tmp_path))
        assert executed == []

    def test_step_can_set_musicxml_path(self, tmp_path):
        xml_path = tmp_path / "score.musicxml"

        def omr_step(ctx):
            ctx.musicxml_path = xml_path
            return ctx

        ctx = Pipeline().pipe(omr_step).run(make_ctx(tmp_path))
        assert ctx.musicxml_path == xml_path
