"""形態素の並びを辞書と照合する検出器の基底クラス。

辞書の1項目は、連続する形態素の条件の並び。条件に指定できるのは`_MORPHEME_FIELDS`の属性で、
値が文字列なら一致、リストならいずれかとの一致を調べる。`_skippable`を付けた形態素は、
文中になくてもよい。`_capture`を付けた形態素は、一致した文字列を`message`の`$1`などに入れる。

属性の名前は、textlint-jaのmorpheme-matchの辞書と同じにしている。取得元の辞書の条件を、
名前を変換せずに使うため。
"""
from __future__ import annotations

import re
from typing import Any, ClassVar

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location

_CAPTURE_REF_RE = re.compile(r"\$\d")

_MORPHEME_FIELDS = (
    "surface_form",
    "pos",
    "pos_detail_1",
    "pos_detail_2",
    "pos_detail_3",
    "conjugated_type",
    "conjugated_form",
    "basic_form",
    "reading",
    "pronunciation",
)


def _token_fields(token) -> dict[str, str]:
    """Janomeの形態素を、辞書と同じ属性名のdictに変換する。"""
    parts = token.part_of_speech.split(",")
    return {
        "surface_form": token.surface,
        "pos": parts[0] if len(parts) > 0 else "",
        "pos_detail_1": parts[1] if len(parts) > 1 else "",
        "pos_detail_2": parts[2] if len(parts) > 2 else "",
        "pos_detail_3": parts[3] if len(parts) > 3 else "",
        "conjugated_type": token.infl_type,
        "conjugated_form": token.infl_form,
        "basic_form": token.base_form,
        "reading": token.reading,
        "pronunciation": token.phonetic,
    }


def _expected_match(expected: dict, actual: dict) -> bool:
    for field in _MORPHEME_FIELDS:
        if field not in expected:
            continue
        constraint = expected[field]
        actual_value = actual.get(field, "")
        if isinstance(constraint, list):
            if actual_value not in constraint:
                return False
        elif isinstance(constraint, str):
            if actual_value != constraint:
                return False
    return True


def _match_at(
    expected_tokens: list[dict],
    actual_tokens: list[dict],
    start: int,
) -> tuple[int, dict[str, str]] | None:
    """`start`の位置から照合し、(一致した形態素の数, `_capture`ごとの文字列)を返す。

    一致しなければNoneを返す。
    """
    actual_idx = start
    captures: dict[str, str] = {}
    for exp in expected_tokens:
        if actual_idx >= len(actual_tokens):
            if exp.get("_skippable"):
                continue
            return None
        actual = actual_tokens[actual_idx]
        if _expected_match(exp, actual):
            if "_capture" in exp:
                captures[exp["_capture"]] = actual["surface_form"]
            actual_idx += 1
        elif exp.get("_skippable"):
            continue
        else:
            return None
    return actual_idx - start, captures


class MorphemeMatchDetector:
    name: ClassVar[str] = ""
    description: ClassVar[str] = ""
    severity: ClassVar[str] = "low"

    def __init__(
        self,
        entries: list[dict[str, Any]] | None = None,
        extra_patterns: list[dict[str, Any]] | None = None,
    ) -> None:
        self._tokenizer = get_tokenizer()
        self._entries: list[dict[str, Any]] = entries or []
        self._extra_patterns: list[dict[str, Any]] = extra_patterns or []

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[tuple[str, str], dict] = {}
        for file_path, line_no, text in parsed_lines:
            tokens = list(self._tokenizer.tokenize(text))
            actuals = [_token_fields(t) for t in tokens]
            for entry in self._entries:
                expected = entry.get("tokens", [])
                if not expected:
                    continue
                for start in range(len(actuals)):
                    match = _match_at(expected, actuals, start)
                    if match is None or match[0] == 0:
                        continue
                    consumed, captures = match
                    matched_text = "".join(
                        actuals[start + i]["surface_form"]
                        for i in range(consumed)
                    )
                    key = (entry.get("id", ""), matched_text)
                    item = groups.setdefault(
                        key,
                        {
                            "id": entry.get("id", ""),
                            "message": _CAPTURE_REF_RE.sub(
                                lambda m: captures.get(m.group(0), ""),
                                entry.get("message", ""),
                            ),
                            "text": matched_text,
                            "locations": [],
                        },
                    )
                    item["locations"].append(
                        make_location(file_path, line_no, text)
                    )
            for pat in self._extra_patterns:
                phrase = pat.get("pattern", "")
                if not phrase:
                    continue
                if phrase in text:
                    pid = pat.get("id", f"extra:{phrase}")
                    key = (pid, phrase)
                    item = groups.setdefault(
                        key,
                        {
                            "id": pid,
                            "message": pat.get("message", ""),
                            "text": phrase,
                            "locations": [],
                        },
                    )
                    item["locations"].append(
                        make_location(file_path, line_no, text)
                    )
        return [
            Finding(
                detector=self.name,
                text=item["text"],
                locations=tuple(item["locations"][:10]),
                count=len(item["locations"]),
                severity=self.severity,
                extra={
                    "id": item["id"],
                    "message": item["message"],
                },
            )
            for item in groups.values()
        ]
