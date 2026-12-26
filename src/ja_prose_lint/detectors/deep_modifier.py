from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class DeepModifier:
    name = "deep_modifier"
    description = "「使う人」「青い空」のように、基本形の動詞・形容詞の直後に名詞がある箇所が3つ以上の文"
    severity = "low"

    def __init__(self, min_count: int = 3) -> None:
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
                modifier_count = 0
                for i, tok in enumerate(tokens):
                    if not tok.part_of_speech.startswith(("動詞", "形容詞")):
                        continue
                    if tok.infl_form not in ("基本形", "連体形"):
                        continue
                    if i + 1 < len(tokens) and tokens[i + 1].part_of_speech.startswith("名詞"):
                        modifier_count += 1
                if modifier_count >= self.min_count:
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
                            extra={"modifier_count": modifier_count, "length": len(s)},
                        )
                    )
        return findings
