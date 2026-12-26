from __future__ import annotations

from dataclasses import dataclass
from typing import Type

from .core import Detector


@dataclass(frozen=True)
class DetectorMeta:
    name: str
    description: str
    severity: str
    cls: Type[Detector]


def list_detectors() -> list[DetectorMeta]:
    from . import detectors as D

    classes: list[Type[Detector]] = [
        D.LowFreqTerms,
        D.RepeatedPhrases,
        D.POSErrors,
        D.DoubledNo,
        D.SentenceLength,
        D.Nominalization,
        D.MixedStyle,
        D.DeepModifier,
        D.BracketConsistency,
        D.NotationVariance,
        D.RedundantExpression,
        D.LongSentenceNoComma,
        D.MaxComma,
        D.PunctuationBracket,
        D.ContinuousKanji,
        D.NumberMixed,
        D.UnmatchedBracket,
        D.HankakuKana,
        D.InvisibleChars,
        D.FullWidthMarks,
        D.RaDropping,
        D.DoubleNegative,
        D.DoubledGa,
        D.SuccessiveWord,
        D.WeakPhrase,
        D.JaEnSpacing,
        D.KatakanaEndHyphen,
        D.KanjiAbusage,
    ]
    return [
        DetectorMeta(
            name=cls.name,
            description=cls.description,
            severity=cls.severity,
            cls=cls,
        )
        for cls in classes
    ]
