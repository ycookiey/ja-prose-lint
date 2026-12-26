from __future__ import annotations

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location


class SuccessiveWord:
    """「結果結果」のような、入力や貼り付けの誤りを指摘する。

    助詞・助動詞・記号は、正しい文でも連続することがあるため除く。
    """

    name = "successive_word"
    description = "同じ語の連続。1文字の語、助詞、助動詞、記号は除く"
    severity = "medium"

    _SKIP_POS = ("記号", "助詞", "助動詞", "BOS/EOS")

    def __init__(self) -> None:
        self._tokenizer = get_tokenizer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            tokens = list(self._tokenizer.tokenize(text))
            for i in range(len(tokens) - 1):
                a, b = tokens[i], tokens[i + 1]
                if a.surface != b.surface:
                    continue
                if len(a.surface) <= 1:
                    continue
                pos = a.part_of_speech.split(",")[0]
                if pos in self._SKIP_POS:
                    continue
                term = a.surface
                groups.setdefault(term, []).append(
                    make_location(file_path, line_no, text, word=term)
                )
        return [
            Finding(
                detector=self.name,
                text=f"{term}{term}",
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={"word": term},
            )
            for term, locs in groups.items()
        ]
