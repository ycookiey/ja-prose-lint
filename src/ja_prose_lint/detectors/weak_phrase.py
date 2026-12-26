from __future__ import annotations

from ..dict_loader import load_dict
from ._morpheme_match import MorphemeMatchDetector


class WeakPhrase(MorphemeMatchDetector):
    """「かもしれません」は、検出できないことがある。

    前の語によっては、Janomeが「かも」を「か」と「も」に分け、辞書の項目と一致しない。
    """

    name = "weak_phrase"
    description = "「かもしれない」などの弱い表現"
    severity = "low"

    def __init__(self) -> None:
        data = load_dict("weak_phrase")
        super().__init__(
            entries=data.get("entries", []),
            extra_patterns=data.get("extra_patterns", []),
        )
