from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class LongSentenceNoComma:
    name = "long_sentence_no_comma"
    description = "読点のない60文字以上の文"
    severity = "medium"

    def __init__(self, min_length: int = 60) -> None:
        self.min_length = min_length

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for file_path, line_no, text in parsed_lines:
            for piece in _SENTENCE_SPLIT.split(text):
                s = piece.strip()
                if not s:
                    continue
                if (
                    len(s) >= self.min_length
                    and "、" not in s
                    and "，" not in s
                ):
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
                            extra={"length": len(s)},
                        )
                    )
        findings.sort(key=lambda f: -f.extra.get("length", 0))
        return findings
