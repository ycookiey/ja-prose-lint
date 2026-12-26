from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location


class ContinuousKanji:
    name = "continuous_kanji"
    description = "7文字以上続く漢字"
    severity = "low"

    def __init__(self, max_length: int = 6) -> None:
        self.max_length = max_length
        self._pattern = re.compile(rf"[一-龯々]{{{max_length + 1},}}")

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._pattern.finditer(text):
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
                extra={"length": len(term)},
            )
            for term, locs in groups.items()
        ]
