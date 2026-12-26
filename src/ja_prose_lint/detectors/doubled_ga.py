from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class DoubledGa:
    name = "doubled_ga"
    description = "接続助詞の「が」を2回以上使った文"
    severity = "medium"

    def __init__(self, min_count: int = 2) -> None:
        self.min_count = min_count
        self._tokenizer = get_tokenizer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for file_path, line_no, text in parsed_lines:
            for piece in _SENTENCE_SPLIT.split(text):
                s = piece.strip()
                if not s:
                    continue
                tokens = list(self._tokenizer.tokenize(s))
                ga_count = 0
                for tok in tokens:
                    if tok.surface != "が":
                        continue
                    parts = tok.part_of_speech.split(",")
                    if not parts[0].startswith("助詞"):
                        continue
                    sub = parts[1] if len(parts) > 1 else ""
                    if sub == "接続助詞":
                        ga_count += 1
                if ga_count >= self.min_count:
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
                            extra={"ga_count": ga_count},
                        )
                    )
        return findings
