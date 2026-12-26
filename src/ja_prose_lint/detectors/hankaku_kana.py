from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location


class HankakuKana:
    name = "hankaku_kana"
    description = "半角カタカナと、半角の句読点・かぎ括弧・中点"
    severity = "medium"

    _PATTERN = re.compile(r"[｡-ﾟ]+")

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._PATTERN.finditer(text):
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
