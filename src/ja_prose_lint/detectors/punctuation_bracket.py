from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location


class PunctuationBracket:
    name = "punctuation_bracket"
    description = "閉じ括弧の直前の句点"
    severity = "low"

    _PATTERN = re.compile(r"[。．] *[)）」』】］]")

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._PATTERN.finditer(text):
                token = m.group(0)
                groups.setdefault(token, []).append(
                    make_location(file_path, line_no, text)
                )
        return [
            Finding(
                detector=self.name,
                text=token,
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={},
            )
            for token, locs in groups.items()
        ]
