from __future__ import annotations

import re

from ..core import Finding, Location, ParsedLine
from ..utils import make_location


class KatakanaEndHyphen:
    """末尾の長音記号の有無だけが異なるカタカナ語の組を指摘する。

    どちらが正しいかは判断せず、文書の中に両方がある組だけを指摘する。そのため辞書は不要。
    """

    name = "katakana_end_hyphen"
    description = "「コンピュータ」と「コンピューター」のような、末尾の長音記号の有無の混在"
    severity = "low"

    _KATAKANA = re.compile(r"[ァ-ヶー]{2,}")

    def __init__(self) -> None:
        pass

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        words: dict[str, list[Location]] = {}
        for file_path, line_no, text in parsed_lines:
            for m in self._KATAKANA.finditer(text):
                w = m.group(0)
                words.setdefault(w, []).append(
                    make_location(file_path, line_no, text)
                )

        findings: list[Finding] = []
        emitted: set[str] = set()
        for w in sorted(words.keys()):
            if not w.endswith("ー"):
                continue
            stem = w[:-1]
            if len(stem) < 2:
                continue
            if stem in words and w not in emitted and stem not in emitted:
                emitted.add(w)
                emitted.add(stem)
                findings.append(
                    Finding(
                        detector=self.name,
                        text=f"{w}と{stem}が混在",
                        locations=tuple(words[w][:3] + words[stem][:3]),
                        count=len(words[w]) + len(words[stem]),
                        severity=self.severity,
                        extra={
                            "with_hyphen": w,
                            "without_hyphen": stem,
                            "with_count": len(words[w]),
                            "without_count": len(words[stem]),
                        },
                    )
                )
        return findings
