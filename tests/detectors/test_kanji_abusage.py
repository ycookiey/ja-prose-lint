from __future__ import annotations

import pytest

from ja_prose_lint.detectors import KanjiAbusage


def _pairs(text):
    return {
        (f.text, f.extra["suggestion"])
        for f in KanjiAbusage().detect([("t.md", 1, text)])
    }


@pytest.mark.parametrize(
    ("text", "found", "suggestion"),
    [
        ("関数の返却値を使う。", "関数の返却値", "関数の返り値"),
        ("思わず頭をかしげる。", "頭をかしげる", "首をかしげる"),
        ("看板が目に止まった。", "目に止まっ", "目に留まっ"),
        ("取り付くひまもない。", "取り付くひまもない", "取り付く島もない"),
        ("喝入れをする。", "喝入れ", "活入れ"),  # 省略できるグループに一致する文字列がない場合
        ("馬脚を晒す。", "馬脚を晒す", "馬脚を露わす"),
    ],
)
def test_regex_entries_match_and_expand_groups(text, found, suggestion):
    assert (found, suggestion) in _pairs(text)


def test_match_across_two_words_is_ignored():
    assert _pairs("機器管理の手順。") == set()
    assert _pairs("感覚器管の病気。") == {("器管", "器官")}


def test_counts_every_occurrence():
    lines = [("t.md", 1, "有頂点と有頂点。"), ("t.md", 2, "有頂点。")]
    (finding,) = KanjiAbusage().detect(lines)
    assert finding.count == 3
