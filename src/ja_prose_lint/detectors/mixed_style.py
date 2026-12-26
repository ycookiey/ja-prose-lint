from __future__ import annotations

import re

from ..core import Finding, Location, ParsedLine
from ..utils import get_tokenizer, make_location

_SENTENCE_SPLIT = re.compile(r"(?<=[。．])")


class MixedStyle:
    name = "mixed_style"
    description = "「だ・である」と「です・ます」の混在"
    severity = "medium"

    DEARU_FORMS = {"である", "だ"}
    DESUMASU_FORMS = {"です", "ます"}

    def __init__(self) -> None:
        self._tokenizer = get_tokenizer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        dearu_locs: list[Location] = []
        desumasu_locs: list[Location] = []
        dearu_count = 0
        desumasu_count = 0
        for file_path, line_no, text in parsed_lines:
            for piece in _SENTENCE_SPLIT.split(text):
                s = piece.strip()
                if not s:
                    continue
                tokens = list(self._tokenizer.tokenize(s))
                for tok in reversed(tokens):
                    if not tok.part_of_speech.startswith("助動詞"):
                        continue
                    if tok.infl_form == "体言接続":  # 「主な機能」のように、名詞の前にある「な」
                        continue
                    if tok.base_form in self.DEARU_FORMS:
                        dearu_count += 1
                        if len(dearu_locs) < 3:
                            dearu_locs.append(
                                make_location(file_path, line_no, text, sentence=s, style="dearu")
                            )
                        break
                    if tok.base_form in self.DESUMASU_FORMS:
                        desumasu_count += 1
                        if len(desumasu_locs) < 3:
                            desumasu_locs.append(
                                make_location(file_path, line_no, text, sentence=s, style="desumasu")
                            )
                        break
        if dearu_count > 0 and desumasu_count > 0:
            return [
                Finding(
                    detector=self.name,
                    text="「だ・である」と「です・ます」が混在",
                    locations=tuple(dearu_locs + desumasu_locs),
                    count=dearu_count + desumasu_count,
                    severity=self.severity,
                    extra={
                        "dearu_count": dearu_count,
                        "desumasu_count": desumasu_count,
                    },
                )
            ]
        return []
