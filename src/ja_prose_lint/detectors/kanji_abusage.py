from __future__ import annotations

import re

from ..core import Finding, ParsedLine
from ..dict_loader import load_dict
from ..utils import get_tokenizer, make_location

_GROUP_REF_RE = re.compile(r"\$(\d)")


def _expand(template: str, match: re.Match[str]) -> str:
    """修正候補の`$1`〜`$9`を、正規表現のグループに一致した文字列に置き換える。"""

    def group(ref: re.Match[str]) -> str:
        n = int(ref.group(1))
        return (match.group(n) or "") if n <= match.re.groups else ref.group(0)

    return _GROUP_REF_RE.sub(group, template)


def _straddles_words(text: str, start: int, end: int) -> bool:
    """一致した範囲の両端が単語の途中ならTrueを返す（「機器｜管理」の「器管」など）。"""
    edges = {0}
    pos = 0
    for token in get_tokenizer().tokenize(text):
        # Janomeは前後の空白を捨てるので、形態素の位置は元の文から探す
        pos = text.index(token.surface, pos)
        edges.add(pos)
        pos += len(token.surface)
        edges.add(pos)
    return start not in edges and end not in edges


class KanjiAbusage:
    name = "kanji_abusage"
    description = "「例外を補足」「論戦を張る」などの語句の誤用"
    severity = "medium"

    def __init__(self) -> None:
        data = load_dict("kanji_abusage")
        self._entries: list[tuple[re.Pattern[str], str, str]] = [
            (
                re.compile(item["pattern"]),
                item.get("suggestion", ""),
                item.get("note", ""),
            )
            for item in data.get("patterns", [])
            if item.get("pattern")
        ]

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[tuple[str, str], dict] = {}
        for file_path, line_no, text in parsed_lines:
            for pattern, suggestion, note in self._entries:
                for m in pattern.finditer(text):
                    if _straddles_words(text, m.start(), m.end()):
                        continue
                    entry = groups.setdefault(
                        (m.group(0), _expand(suggestion, m)),
                        {"note": note, "locations": []},
                    )
                    entry["locations"].append(
                        make_location(file_path, line_no, text)
                    )
        return [
            Finding(
                detector=self.name,
                text=matched,
                locations=tuple(entry["locations"][:10]),
                count=len(entry["locations"]),
                severity=self.severity,
                extra={"suggestion": suggestion, "note": entry["note"]},
            )
            for (matched, suggestion), entry in groups.items()
        ]
