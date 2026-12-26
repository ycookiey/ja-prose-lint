"""問題のない文章を、検出器が指摘しないことのテスト。"""
from __future__ import annotations

from ja_prose_lint.detectors import (
    BracketConsistency,
    ContinuousKanji,
    DeepModifier,
    DoubleNegative,
    DoubledGa,
    DoubledNo,
    FullWidthMarks,
    HankakuKana,
    InvisibleChars,
    JaEnSpacing,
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


def test_low_freq_terms_skip_high_freq():
    text = "研究は重要だ。研究は重要だ。研究は重要だ。"
    fs = LowFreqTerms(min_count=2, max_count=5).detect([("t.md", 1, text)])
    assert all(f.count >= 2 for f in fs)


def test_repeated_phrases_no_repeats():
    fs = RepeatedPhrases().detect(
        [("t.md", 1, "今日は天気が良いので散歩に出かけたい気分だ。")]
    )
    assert len(fs) == 0


def test_pos_errors_licit_particle_pair():
    fs = POSErrors().detect(
        [("t.md", 1, "これでは進まない。これには注意。彼への手紙。")]
    )
    assert len(fs) == 0


def test_doubled_no_two_no_ok():
    fs = DoubledNo().detect([("t.md", 1, "私の本の表紙。")])
    assert len(fs) == 0


def test_sentence_length_short_ok():
    fs = SentenceLength(max_length=50).detect([("t.md", 1, "短い文。")])
    assert len(fs) == 0


def test_nominalization_single_ok():
    fs = Nominalization(min_count=2).detect([("t.md", 1, "実行することは難しい。")])
    assert len(fs) == 0


def test_mixed_style_uniform_dearu():
    fs = MixedStyle().detect(
        [("t.md", 1, "本日は晴天である。明日も晴天である。")]
    )
    assert len(fs) == 0


def test_mixed_style_uniform_desumasu():
    fs = MixedStyle().detect(
        [("t.md", 1, "本日は晴天です。明日も晴天です。")]
    )
    assert len(fs) == 0


def test_deep_modifier_simple_sentence():
    fs = DeepModifier().detect([("t.md", 1, "彼は走る。")])
    assert len(fs) == 0


def test_bracket_consistency_single_style():
    fs = BracketConsistency().detect(
        [("t.md", 1, "「これ」と「あれ」を比べる。「ここ」も含む。")]
    )
    assert len(fs) == 0


def test_notation_variance_uniform():
    fs = NotationVariance().detect(
        [("t.md", 1, "コンピューターは便利。コンピューターも強力。")]
    )
    assert len(fs) == 0


def test_redundant_expression_clean():
    fs = RedundantExpression().detect([("t.md", 1, "彼は走る。")])
    assert len(fs) == 0


def test_long_sentence_no_comma_short_ok():
    fs = LongSentenceNoComma(min_length=20).detect([("t.md", 1, "短い文。")])
    assert len(fs) == 0


def test_max_comma_few_commas_ok():
    fs = MaxComma(max_count=3).detect([("t.md", 1, "A、B。")])
    assert len(fs) == 0


def test_punctuation_bracket_clean():
    fs = PunctuationBracket().detect([("t.md", 1, "彼は言った。")])
    assert len(fs) == 0


def test_continuous_kanji_below_threshold():
    fs = ContinuousKanji().detect([("t.md", 1, "三文字漢字は許容範囲。")])
    assert len(fs) == 0


def test_number_mixed_arabic_only():
    fs = NumberMixed().detect([("t.md", 1, "1個目と2個目を比較。")])
    assert len(fs) == 0


def test_number_mixed_kanji_only():
    fs = NumberMixed().detect([("t.md", 1, "一つ目と二つ目を比較。")])
    assert len(fs) == 0


def test_number_mixed_no_false_positive_ichiza():
    fs = NumberMixed().detect([("t.md", 1, "一座を構える。3個ある。")])
    assert len(fs) == 0


def test_unmatched_bracket_matched():
    fs = UnmatchedBracket().detect([("t.md", 1, "これは「正しい」表現。")])
    assert len(fs) == 0


def test_hankaku_kana_full_width_ok():
    fs = HankakuKana().detect([("t.md", 1, "カタカナは全角で書く。")])
    assert len(fs) == 0


def test_invisible_chars_plain_text():
    fs = InvisibleChars().detect([("t.md", 1, "普通の日本語の文。")])
    assert len(fs) == 0


def test_full_width_marks_ascii_marks_ok():
    fs = FullWidthMarks().detect([("t.md", 1, "本当に?")])
    assert len(fs) == 0


def test_ra_dropping_proper_form():
    fs = RaDropping().detect([("t.md", 1, "見られるかどうか試す。")])
    assert len(fs) == 0


def test_double_negative_single_negative():
    fs = DoubleNegative().detect([("t.md", 1, "行かない。")])
    assert len(fs) == 0


def test_doubled_ga_single_ga():
    fs = DoubledGa().detect([("t.md", 1, "行ったが、結果は出た。")])
    assert len(fs) == 0


def test_successive_word_no_repeat():
    fs = SuccessiveWord().detect([("t.md", 1, "結果を示す。")])
    assert len(fs) == 0


def test_weak_phrase_assertive():
    fs = WeakPhrase().detect([("t.md", 1, "これは正しい。")])
    assert len(fs) == 0


def test_ja_en_spacing_uniform():
    fs = JaEnSpacing().detect([("t.md", 1, "Pythonでlintをかける。")])
    assert len(fs) == 0


def test_katakana_end_hyphen_uniform():
    fs = KatakanaEndHyphen().detect(
        [("t.md", 1, "コンピューターは便利。コンピューターも強力。")]
    )
    assert len(fs) == 0


def test_kanji_abusage_clean():
    fs = KanjiAbusage().detect([("t.md", 1, "例外を捕捉する処理。")])
    assert len(fs) == 0


def test_mixed_style_ignores_na_before_a_noun():
    lines = [("t.md", 1, "主な機能"), ("t.md", 2, "必要なものを示します。")]
    assert MixedStyle().detect(lines) == []
