from __future__ import annotations

import re

from ..core import Finding, Location, ParsedLine
from ..utils import make_location


class NotationVariance:
    """編集距離の近いカタカナ語の組を、表記ゆれの候補として指摘する。

    文書の中の語どうしを比べるので、語をあらかじめ登録しなくてよい。すべての組を比較するため、
    `min_length`より短い語は対象から除き、比較の回数を抑える。
    """

    name = "notation_variance"
    description = "1文字の追加・削除・置換だけが異なる、4文字以上のカタカナ語の組"
    severity = "low"

    _KATAKANA = re.compile(r"[ァ-ヶー]{2,}")

    def __init__(self, max_edit_distance: int = 1, min_length: int = 4) -> None:
        self.max_edit_distance = max_edit_distance
        self.min_length = min_length

    @staticmethod
    def _edit_distance(a: str, b: str) -> int:
        if a == b:
            return 0
        if not a:
            return len(b)
        if not b:
            return len(a)
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, 1):
            curr = [i] + [0] * len(b)
            for j, cb in enumerate(b, 1):
                cost = 0 if ca == cb else 1
                curr[j] = min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost)
            prev = curr
        return prev[-1]

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        word_locations: dict[str, list[Location]] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._KATAKANA.finditer(text):
                word = m.group(0)
                if len(word) < self.min_length:
                    continue
                word_locations.setdefault(word, []).append(
                    make_location(file_path, line_no, text)
                )

        words = sorted(word_locations.keys())
        findings: list[Finding] = []
        seen: set[tuple[str, str]] = set()
        for i, a in enumerate(words):
            for b in words[i + 1 :]:
                if abs(len(a) - len(b)) > self.max_edit_distance:
                    continue
                d = self._edit_distance(a, b)
                if 0 < d <= self.max_edit_distance:
                    key = (a, b) if a < b else (b, a)
                    if key in seen:
                        continue
                    seen.add(key)
                    locs = word_locations[a] + word_locations[b]
                    findings.append(
                        Finding(
                            detector=self.name,
                            text=f"{a} ↔ {b}",
                            locations=tuple(locs[:10]),
                            count=len(word_locations[a]) + len(word_locations[b]),
                            severity=self.severity,
                            extra={
                                "variant_a": a,
                                "variant_b": b,
                                "edit_distance": d,
                                "count_a": len(word_locations[a]),
                                "count_b": len(word_locations[b]),
                            },
                        )
                    )
        findings.sort(key=lambda f: -f.count)
        return findings
