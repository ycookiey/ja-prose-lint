from __future__ import annotations

from typing import Iterable

from .core import Detector, Finding, ParsedLine


class Pipeline:
    """検出器を順に実行し、指摘を1つのリストにまとめる。"""

    def __init__(self, detectors: Iterable[Detector]) -> None:
        self.detectors: list[Detector] = list(detectors)

    def run(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        all_findings: list[Finding] = []
        for det in self.detectors:
            all_findings.extend(det.detect(parsed_lines))
        return all_findings


def default_pipeline() -> Pipeline:
    from . import detectors as D

    return Pipeline(
        [
            D.LowFreqTerms(),
            D.RepeatedPhrases(),
            D.POSErrors(),
            D.DoubledNo(),
            D.SentenceLength(),
            D.Nominalization(),
            D.MixedStyle(),
            D.DeepModifier(),
            D.BracketConsistency(),
            D.NotationVariance(),
            D.RedundantExpression(),
            D.LongSentenceNoComma(),
            D.MaxComma(),
            D.PunctuationBracket(),
            D.ContinuousKanji(),
            D.NumberMixed(),
            D.UnmatchedBracket(),
            D.HankakuKana(),
            D.InvisibleChars(),
            D.FullWidthMarks(),
            D.RaDropping(),
            D.DoubleNegative(),
            D.DoubledGa(),
            D.SuccessiveWord(),
            D.WeakPhrase(),
            D.JaEnSpacing(),
            D.KatakanaEndHyphen(),
            D.KanjiAbusage(),
        ]
    )
