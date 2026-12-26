from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location


class FullWidthMarks:
    """論文や技術文書では、感嘆符と疑問符を通常は使わないため指摘する。半角は対象外。"""

    name = "full_width_marks"
    description = "全角の感嘆符と疑問符"
    severity = "low"

    _PATTERN = re.compile(r"[！？]")

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._PATTERN.finditer(text):
                ch = m.group(0)
                groups.setdefault(ch, []).append(
                    make_location(file_path, line_no, text)
                )
        return [
            Finding(
                detector=self.name,
                text=ch,
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={},
            )
            for ch, locs in groups.items()
        ]
