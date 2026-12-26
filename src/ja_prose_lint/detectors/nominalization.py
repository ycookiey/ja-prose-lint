from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class Nominalization:
    """形式名詞が重なると、文が抽象的で冗長になりやすいため指摘する。"""

    name = "nominalization"
    description = "「こと」「もの」「ため」を合わせて2回以上使った文"
    severity = "low"

    NOMINALIZERS = {"こと", "もの", "ため"}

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
                count = sum(
                    1
                    for t in tokens
                    if t.surface in self.NOMINALIZERS
                    and t.part_of_speech.startswith("名詞")
                )
                if count >= self.min_count:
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
                            extra={"nominalizer_count": count, "length": len(s)},
                        )
                    )
        return findings
