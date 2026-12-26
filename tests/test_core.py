from __future__ import annotations

from ja_prose_lint.core import Detector, Finding, Location


def test_location_basic():
    loc = Location(file="t.tex", file_name="t.tex", line=1, context="x")
    assert loc.file == "t.tex"
    assert loc.line == 1
    assert loc.extra == {}


def test_finding_basic():
    loc = Location(file="t.tex", file_name="t.tex", line=1, context="x")
    f = Finding(detector="test", text="foo", locations=(loc,), count=1)
    assert f.detector == "test"
    assert f.count == 1
    assert f.severity == "medium"
    assert f.locations == (loc,)


def test_detector_protocol_is_satisfied_by_concrete_class():
    class Dummy:
        name = "dummy"
        description = "test"
        severity = "low"

        def detect(self, parsed_lines):
            return []

    d = Dummy()
    assert isinstance(d, Detector)
