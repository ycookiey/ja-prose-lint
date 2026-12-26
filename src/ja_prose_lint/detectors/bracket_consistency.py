from __future__ import annotations

from ..core import Finding, Location, ParsedLine
from ..utils import make_location


class BracketConsistency:
    name = "bracket_consistency"
    description = "「」と『』、()と（）、【】と［］、「、」と「，」、「。」と「．」の混在"
    severity = "low"

    _PAIRS: tuple[tuple[str, str], ...] = (
        ("「」", "『』"),
        ("()", "（）"),
        ("【】", "［］"),
        ("、", "，"),
        ("。", "．"),
    )

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for a, b in self._PAIRS:
            a_count = 0
            b_count = 0
            a_locs: list[Location] = []
            b_locs: list[Location] = []
            for file_path, line_no, text in parsed_lines:
                a_hit = sum(text.count(ch) for ch in a)
                b_hit = sum(text.count(ch) for ch in b)
                if a_hit:
                    a_count += a_hit
                    if len(a_locs) < 3:
                        a_locs.append(make_location(file_path, line_no, text, style=a))
                if b_hit:
                    b_count += b_hit
                    if len(b_locs) < 3:
                        b_locs.append(make_location(file_path, line_no, text, style=b))
            if a_count > 0 and b_count > 0:
                findings.append(
                    Finding(
                        detector=self.name,
                        text=f"{a}と{b}が混在",
                        locations=tuple(a_locs + b_locs),
                        count=a_count + b_count,
                        severity=self.severity,
                        extra={
                            "a": a,
                            "b": b,
                            "a_count": a_count,
                            "b_count": b_count,
                        },
                    )
                )
        return findings
