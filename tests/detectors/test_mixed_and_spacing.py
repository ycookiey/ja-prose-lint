from __future__ import annotations

from ja_prose_lint.detectors import JaEnSpacing, MixedStyle


def test_ja_en_spacing_covers_all_common_kanji():
    lines = [("t.md", 1, "日本語text を使う。"), ("t.md", 2, "論文 A を読む。")]
    (finding,) = JaEnSpacing().detect(lines)
    assert finding.extra["no_space"] == 1


def test_mixed_style_still_finds_da():
    lines = [("t.md", 1, "これは例だ。"), ("t.md", 2, "これは例です。")]
    assert MixedStyle().detect(lines)
