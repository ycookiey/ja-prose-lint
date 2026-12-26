from __future__ import annotations

from typing import Any

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location


def _classify_pair(t1: dict[str, str], t2: dict[str, str]) -> tuple[str, str, str] | None:
    """誤りの疑いがある組なら(パターン名, 重要度, 説明)を返す。"""
    p1, d1 = t1["pos"], t1["pos_detail_1"]
    p2, d2 = t2["pos"], t2["pos_detail_1"]
    if p1 == "助詞" and p2 == "助詞":
        if d1 and d1 == d2:
            return (
                "助詞+助詞",
                "high",
                "同じ種類の助詞が連続",
            )
        return None
    if p1 == "接続詞" and p2 == "接続詞":
        return ("接続詞+接続詞", "high", "接続詞が連続")
    if p1 == "記号" and p2 == "記号":
        if d1 == "句点" and d2 == "句点":
            return ("句点+句点", "high", "句点が連続")
        if d1 == "読点" and d2 == "読点":
            return ("読点+読点", "high", "読点が連続")
        return None
    if p1 == "接頭詞" and p2 == "接頭詞":
        return ("接頭詞+接頭詞", "medium", "接頭詞が連続")
    return None


class POSErrors:
    """同じ種類の語が2つ続く箇所を、誤字の候補として指摘する。

    助詞は、正しい組み合わせの一覧を持たず、品詞の細分類が同じかどうかで判定する。
    「では」は格助詞と係助詞なので指摘せず、「をに」は格助詞が2つなので指摘する。
    """

    name = "pos_errors"
    description = "接続詞・句点・読点・接頭詞の連続と、同じ種類の助詞の連続"
    severity = "high"

    def __init__(self) -> None:
        self._tokenizer = get_tokenizer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[tuple[str, str], dict[str, Any]] = {}

        for file_path, line_no, text in parsed_lines:
            tokens: list[dict[str, str]] = []
            for token in self._tokenizer.tokenize(text):
                if not token.surface:
                    continue
                parts = token.part_of_speech.split(",")
                tokens.append(
                    {
                        "surface": token.surface,
                        "pos": parts[0] if parts else "",
                        "pos_detail_1": parts[1] if len(parts) > 1 else "",
                    }
                )

            for i in range(len(tokens) - 1):
                t1, t2 = tokens[i], tokens[i + 1]
                classified = _classify_pair(t1, t2)
                if classified is None:
                    continue
                pattern_name, severity, description = classified
                err_text = t1["surface"] + t2["surface"]
                key = (pattern_name, err_text)
                if key not in groups:
                    groups[key] = {
                        "pattern": pattern_name,
                        "text": err_text,
                        "severity": severity,
                        "description": description,
                        "locations": [],
                    }
                groups[key]["locations"].append(
                    make_location(
                        file_path,
                        line_no,
                        text,
                        token1=t1["surface"],
                        token2=t2["surface"],
                    )
                )

        findings: list[Finding] = []
        for entry in groups.values():
            findings.append(
                Finding(
                    detector=self.name,
                    text=entry["text"],
                    locations=tuple(entry["locations"]),
                    count=len(entry["locations"]),
                    severity=entry["severity"],
                    extra={
                        "pattern": entry["pattern"],
                        "description": entry["description"],
                    },
                )
            )

        findings.sort(
            key=lambda f: (
                0 if f.severity == "high" else 1,
                -f.count,
                f.text,
            )
        )
        return findings
