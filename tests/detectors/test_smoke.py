from __future__ import annotations

from ja_prose_lint import Finding, list_detectors

# 多くの検出器が反応する文を集めたもの
SAMPLE_PARSED_LINES = [
    ("t.md", 1, "機械学習モデルは強力である。機械学習モデルは強力である。"),
    ("t.md", 2, "をに"),
    ("t.md", 3, "Xの研究の手法の改善が必要である。"),
    ("t.md", 4, "こ" * 120 + "。"),
    ("t.md", 5, "これを行うことができることがある。"),
    ("t.md", 6, "本日は晴天である。明日は雨です。"),
    ("t.md", 7, "彼が見た美しい結果を示す重要な発見を得た。"),
    ("t.md", 8, "彼は「これ」と『あれ』と言った。"),
    ("t.md", 9, "コンピュータは便利。コンピューターは強力。"),
    ("t.md", 10, "A、B、C、D、E、F"),
    ("t.md", 11, "彼は言った。)"),
    ("t.md", 12, "機械学習自然言語処理深層学習研究"),
    ("t.md", 13, "1つあり、二つもある"),
    ("t.md", 14, "これは「不完全だ"),
    ("t.md", 15, "ﾊﾝｶｸｶﾅ"),
    ("t.md", 16, "Pythonは便利。Python は強力。"),
    ("t.md", 17, "今日は本当に？"),
    ("t.md", 18, "見れるかどうか試す。"),
    ("t.md", 19, "行かなくはない理由。"),
    ("t.md", 20, "行ったが、結果は不明だが、検討した。"),
    ("t.md", 21, "結果結果を示す。"),
    ("t.md", 22, "例外を補足する処理。"),
    ("t.md", 23, "これは事実だと思う。可能性がある。"),
    ("t.md", 24, "することができる場合もある。"),
]


def test_every_detector_runs_clean():
    for meta in list_detectors():
        instance = meta.cls()
        findings = instance.detect(SAMPLE_PARSED_LINES)
        assert isinstance(findings, list), (
            f"{meta.name}: detect()がリストを返していない: {type(findings)}"
        )
        for f in findings:
            assert isinstance(f, Finding), (
                f"{meta.name}: リストにFinding以外の値がある: {type(f)}"
            )
            assert f.detector == meta.name, (
                f"{meta.name}: Findingのdetectorが検出器の名前と違う: {f.detector!r}"
            )
            assert f.count >= 0
            assert f.severity in {"high", "medium", "low"}


def test_metadata_consistency():
    for meta in list_detectors():
        assert meta.cls.name == meta.name
        assert meta.cls.description == meta.description
        assert meta.cls.severity == meta.severity
