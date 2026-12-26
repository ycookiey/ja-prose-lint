from __future__ import annotations

import re

from ..core import Finding, Location, ParsedLine
from ..utils import get_tokenizer, make_location


class NumberMixed:
    """算用数字と漢数字の混在を指摘する。

    「一覧」「一方」「一般」などを数字と誤認しないように、Janomeの品詞で判定する。

    - 「名詞-数」のうち、半角の算用数字と漢数字を数字とみなす。「人」「本」「枚」などの
      助数詞は別の形態素に分かれるので、その前の「名詞-数」で判定できる。「一行」「一章」の
      ように1語になるものは数えない。
    - 「一つ」〜「九つ」は1つの「名詞-一般」になるので、漢数字で始まり「つ」で終わる語も
      数字とみなす。「千歳」「一座」のような語まで含めると、誤検出になる。
    """

    name = "number_mixed"
    description = "半角の算用数字と漢数字の混在"
    severity = "low"

    _ARABIC_ONLY = re.compile(r"^[0-9]+$")
    _KANJI_NUMERALS = frozenset("一二三四五六七八九十百千万億兆〇零")

    def __init__(self) -> None:
        self._tokenizer = get_tokenizer()

    def _classify(self, token) -> str | None:
        """'arabic'、'kanji'、Noneのいずれかを返す。"""
        parts = token.part_of_speech.split(",")
        if parts[0] != "名詞" or len(parts) < 2:
            return None
        surface = token.surface
        pos2 = parts[1]
        if pos2 == "数":
            if self._ARABIC_ONLY.match(surface):
                return "arabic"
            if any(c in self._KANJI_NUMERALS for c in surface):
                return "kanji"
            return None
        if pos2 == "一般":
            if (
                len(surface) >= 2
                and surface[0] in self._KANJI_NUMERALS
                and surface[-1] == "つ"
            ):
                return "kanji"
        return None

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        arabic_locs: list[Location] = []
        kanji_locs: list[Location] = []
        arabic_count = 0
        kanji_count = 0
        for file_path, line_no, text in parsed_lines:
            a_hits = 0
            k_hits = 0
            for token in self._tokenizer.tokenize(text):
                kind = self._classify(token)
                if kind == "arabic":
                    a_hits += 1
                elif kind == "kanji":
                    k_hits += 1
            if a_hits:
                arabic_count += a_hits
                if len(arabic_locs) < 3:
                    arabic_locs.append(make_location(file_path, line_no, text))
            if k_hits:
                kanji_count += k_hits
                if len(kanji_locs) < 3:
                    kanji_locs.append(make_location(file_path, line_no, text))
        if arabic_count > 0 and kanji_count > 0:
            return [
                Finding(
                    detector=self.name,
                    text="算用数字と漢数字が混在",
                    locations=tuple(arabic_locs + kanji_locs),
                    count=arabic_count + kanji_count,
                    severity=self.severity,
                    extra={
                        "arabic_count": arabic_count,
                        "kanji_count": kanji_count,
                    },
                )
            ]
        return []
