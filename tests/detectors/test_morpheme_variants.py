"""形態素の照合の仕様のテスト。

- `conjugated_form: 基本形`の項目は、基本形だけに一致する（取得元と同じ）。
- `conjugated_form`のない項目は、活用形を問わず一致する。
- `_skippable`の形態素は、あってもなくても一致する。
- `extra_patterns`は、形態素に分けず、同じ文字列があれば一致する。活用形が違えば一致しない。
"""
from __future__ import annotations

import pytest

from ja_prose_lint.detectors import RedundantExpression, WeakPhrase


def _texts(fs):
    return {f.text for f in fs}


def test_weak_phrase_basic_form_omou():
    fs = WeakPhrase().detect([("t.md", 1, "そうだと思う。")])
    assert "思う" in _texts(fs)


def test_weak_phrase_omoimasu_via_separate_entry():
    """「思います」は「思う」とは別の項目に一致する。"""
    fs = WeakPhrase().detect([("t.md", 1, "そうだと思います。")])
    assert "思います" in _texts(fs)


def test_weak_phrase_past_form_is_not_matched():
    """取得元の辞書が「思う」の活用形を限定しているため、「思った」は検出しない。"""
    assert WeakPhrase().detect([("t.md", 1, "そうだと思った。")]) == []


def test_weak_phrase_extra_pattern_conjugation_insensitive():
    """`extra_patterns`の語句は、文の途中にあっても一致する。"""
    fs = WeakPhrase().detect([("t.md", 1, "正しいと思われるが、断定はできない。")])
    assert "と思われる" in _texts(fs)


def test_weak_phrase_kamo_shire_variants():
    """辞書の項目は「かも」と「しれ」だけなので、続く「ない」「ません」を問わず一致する。"""
    fs = WeakPhrase().detect(
        [
            ("t.md", 1, "正しいかもしれない。"),
            ("t.md", 2, "正しいかもしれません。"),
        ]
    )
    assert [(f.text, f.count) for f in fs] == [("かもしれ", 2)]


def test_redundant_expression_dict1_suru_koto_ga_dekiru():
    fs = RedundantExpression().detect([("t.md", 1, "これをすることができる。")])
    assert any("する" in t and "こと" in t for t in _texts(fs))


def test_redundant_expression_dict5_wo_okonau():
    fs = RedundantExpression().detect([("t.md", 1, "調査を行う。")])
    assert any("行う" in t for t in _texts(fs))


def test_redundant_expression_extra_pattern_to_iu_koto():
    fs = RedundantExpression().detect(
        [("t.md", 1, "それはつまり成功するということになる。")]
    )
    assert "ということ" in _texts(fs)


def test_redundant_expression_extra_pattern_suru_koto_ni_yotte():
    fs = RedundantExpression().detect(
        [("t.md", 1, "繰り返し実行することによって精度が上がる。")]
    )
    assert "することによって" in _texts(fs)


def test_morpheme_match_skippable_comma_absent():
    fs = RedundantExpression().detect([("t.md", 1, "これをすることができる。")])
    assert any("こと" in t for t in _texts(fs))


def test_morpheme_match_skippable_comma_present():
    fs = RedundantExpression().detect([("t.md", 1, "これをすることが、できる。")])
    assert any("こと" in t for t in _texts(fs))


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("検証を行う。", '"検証を行う"は冗長な表現です。"検証する"など'),
        ("検索することができる。", '"することができる。"は冗長な表現です。"することが"を省き'),
        ("原因であると言えます。", '"であると言えます"は冗長な表現です。"である" または "と言えます"を省き'),
    ],
)
def test_message_contains_the_matched_words(text, message):
    """取得元のメッセージの`$1`などに、一致した語が入る。"""
    fs = RedundantExpression().detect([("t.md", 1, text)])
    assert [f.extra["message"][: len(message)] for f in fs] == [message]
