from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class SentenceLength:
    name = "sentence_length"
    description = "100文字を超える文"
    severity = "medium"

    def __init__(self, max_length: int = 100) -> None:
        self.max_length = max_length

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for file_path, line_no, text in parsed_lines:
            for piece in _SENTENCE_SPLIT.split(text):
                s = piece.strip()
                if not s:
                    continue
                if len(s) > self.max_length:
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
