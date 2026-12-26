from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location


class DoubleNegative:
    name = "double_negative"
    description = "「ないわけではない」などの二重否定"
    severity = "low"

    PATTERNS = [
        re.compile(r"なくはない"),
        re.compile(r"なくもない"),
        re.compile(r"ないことはない"),
        re.compile(r"ないことはあるまい"),
        re.compile(r"ないわけではない"),
        re.compile(r"ないわけがない"),
        re.compile(r"ないはずがない"),
        re.compile(r"ぬわけではない"),
    ]

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for pat in self.PATTERNS:
                for m in pat.finditer(text):
                    term = m.group(0)
                    groups.setdefault(term, []).append(
                        make_location(file_path, line_no, text)
                    )
        return [
            Finding(
                detector=self.name,
                text=term,
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={},
            )
            for term, locs in groups.items()
        ]
