"""問題のある文章を、検出器が指摘することのテスト。"""
from __future__ import annotations

from ja_prose_lint.detectors import (
    DoubleNegative,
    DoubledGa,
    DoubledNo,
    FullWidthMarks,
    HankakuKana,
    KanjiAbusage,
    KatakanaEndHyphen,
    LongSentenceNoComma,
    LowFreqTerms,
    MaxComma,
    MixedStyle,
    Nominalization,
    NotationVariance,
    NumberMixed,
    POSErrors,
    PunctuationBracket,
    RaDropping,
    RedundantExpression,
    RepeatedPhrases,
    SentenceLength,
    SuccessiveWord,
    UnmatchedBracket,
    WeakPhrase,
)


def test_low_freq_terms():
    parsed = [("t.md", 1, "機械学習研究の手法は重要だ。")]
    fs = LowFreqTerms(min_count=1).detect(parsed)
    assert len(fs) >= 1


def test_repeated_phrases():
    text = "同じ表現の繰り返しが含まれている。同じ表現の繰り返しが含まれている。"
    fs = RepeatedPhrases(min_count=2, min_n=8).detect([("t.md", 1, text)])
    assert len(fs) >= 1


def test_pos_errors():
    fs = POSErrors().detect([("t.md", 1, "それをに渡す。")])
    assert len(fs) >= 1


def test_doubled_no():
    fs = DoubledNo().detect([("t.md", 1, "Xの研究の手法の改善が必要だ。")])
    assert len(fs) >= 1


def test_sentence_length():
    fs = SentenceLength(max_length=50).detect([("t.md", 1, "こ" * 80 + "。")])
    assert len(fs) >= 1


def test_long_sentence_no_comma():
    fs = LongSentenceNoComma(min_length=20).detect(
        [("t.md", 1, "これは長くて読点がない一つの文章として読み続けるのが大変な文章だ。")]
    )
    assert len(fs) >= 1


def test_max_comma():
    fs = MaxComma(max_count=3).detect([("t.md", 1, "A、B、C、D、E、F。")])
    assert len(fs) >= 1


def test_nominalization():
    fs = Nominalization(min_count=2).detect(
        [("t.md", 1, "これを行うことができることがある。")]
    )
    assert len(fs) >= 1


def test_mixed_style():
    fs = MixedStyle().detect(
        [("t.md", 1, "本日は晴天である。明日は雨です。")]
    )
    assert len(fs) >= 1


def test_notation_variance():
    fs = NotationVariance().detect(
        [("t.md", 1, "コンピュータは便利。コンピューターは強力。")]
    )
    assert len(fs) >= 1


def test_katakana_end_hyphen():
    fs = KatakanaEndHyphen().detect(
        [("t.md", 1, "コンピュータは便利。コンピューターは強力。")]
    )
    assert len(fs) >= 1


def test_redundant_expression():
    fs = RedundantExpression().detect(
        [("t.md", 1, "これをすることができる。")]
    )
    assert len(fs) >= 1


def test_punctuation_bracket():
    fs = PunctuationBracket().detect([("t.md", 1, "彼は言った。)")])
    assert len(fs) >= 1


def test_number_mixed():
    fs = NumberMixed().detect([("t.md", 1, "1つあり、二つもある。")])
    assert len(fs) >= 1


def test_unmatched_bracket():
    fs = UnmatchedBracket().detect([("t.md", 1, "これは「不完全だ")])
    assert len(fs) >= 1


def test_hankaku_kana():
    fs = HankakuKana().detect([("t.md", 1, "ﾊﾝｶｸｶﾅが入っている。")])
    assert len(fs) >= 1


def test_full_width_marks():
    fs = FullWidthMarks().detect([("t.md", 1, "本当に？")])
    assert len(fs) >= 1


def test_ra_dropping():
    fs = RaDropping().detect([("t.md", 1, "見れるかどうか試す。")])
    assert len(fs) >= 1


def test_double_negative():
    fs = DoubleNegative().detect([("t.md", 1, "行かなくはない理由。")])
    assert len(fs) >= 1


def test_doubled_ga():
    fs = DoubledGa().detect(
        [("t.md", 1, "行ったが、結果は不明だが、検討した。")]
    )
    assert len(fs) >= 1


def test_successive_word():
    fs = SuccessiveWord().detect([("t.md", 1, "結果結果を示す。")])
    assert len(fs) >= 1


def test_kanji_abusage():
    fs = KanjiAbusage().detect([("t.md", 1, "例外を補足する処理。")])
    assert len(fs) >= 1


def test_weak_phrase():
    fs = WeakPhrase().detect([("t.md", 1, "これは事実だと思う。")])
    assert len(fs) >= 1


def test_weak_phrase_extra_patterns():
    """取得元の辞書にない、`extra_patterns`の語句。"""
    samples = [
        ("t.md", 1, "そうだろう。"),
        ("t.md", 2, "正しいと思われる。"),
        ("t.md", 3, "実装する可能性がある。"),
    ]
    fs = WeakPhrase().detect(samples)
    texts = {f.text for f in fs}
    assert "だろう" in texts
    assert "と思われる" in texts
    assert "可能性がある" in texts


def test_redundant_expression_extra_patterns():
    samples = [
        ("t.md", 1, "ということは正しい。"),
        ("t.md", 2, "実行することによって結果が出る。"),
    ]
    fs = RedundantExpression().detect(samples)
    texts = {f.text for f in fs}
    assert "ということ" in texts
    assert "することによって" in texts
