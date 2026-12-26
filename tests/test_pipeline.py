from __future__ import annotations

from ja_prose_lint import Pipeline, default_pipeline, list_detectors


def test_default_pipeline_has_28_detectors():
    pipeline = default_pipeline()
    assert len(pipeline.detectors) == 28


def test_list_detectors_returns_28():
    metas = list_detectors()
    assert len(metas) == 28
    names = {m.name for m in metas}
    assert "low_freq_terms" in names
    assert "pos_errors" in names
    assert "repeated_phrases" in names
    assert "kanji_abusage" in names
    assert "weak_phrase" in names


def test_default_pipeline_and_registry_agree():
    names = [d.name for d in default_pipeline().detectors]
    assert names == [m.name for m in list_detectors()]


def test_default_pipeline_runs_on_simple_input():
    pipeline = default_pipeline()
    parsed = [("t.md", 1, "これは単純なテスト文章である。")]
    findings = pipeline.run(parsed)
    assert isinstance(findings, list)
    for f in findings:
        assert hasattr(f, "detector")
        assert hasattr(f, "text")
        assert hasattr(f, "locations")


def test_pipeline_with_custom_detector_list():
    from ja_prose_lint.detectors import POSErrors

    pipeline = Pipeline([POSErrors()])
    assert len(pipeline.detectors) == 1
    findings = pipeline.run([("t.md", 1, "をに")])
    assert isinstance(findings, list)
    assert all(f.detector == "pos_errors" for f in findings)
