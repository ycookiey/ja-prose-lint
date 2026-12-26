from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class MaxComma:
    name = "max_comma"
    description = "読点が4つ以上ある文"
    severity = "low"

    def __init__(self, max_count: int = 3) -> None:
        self.max_count = max_count

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for file_path, line_no, text in parsed_lines:
            for piece in _SENTENCE_SPLIT.split(text):
                s = piece.strip()
                if not s:
                    continue
                count = s.count("、") + s.count("，")
                if count > self.max_count:
                    preview = s[:40] + "…" if len(s) > 40 else s
                    findings.append(
                        Finding(
                            detector=self.name,
                            text=preview,
                            locations=(
                                make_location(file_path, line_no, text, sentence=s),
                            ),
                            count=1,
                            severity=self.severity,
                            extra={"comma_count": count, "length": len(s)},
                        )
                    )
        findings.sort(key=lambda f: -f.extra.get("comma_count", 0))
        return findings
