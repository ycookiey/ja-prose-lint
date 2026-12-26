from __future__ import annotations

from ..dict_loader import load_dict
from ._morpheme_match import MorphemeMatchDetector


class RedundantExpression(MorphemeMatchDetector):
    name = "redundant_expression"
    description = "「することができる」などの冗長な表現"
    severity = "low"

    def __init__(self) -> None:
        data = load_dict("redundant_expression")
        super().__init__(
            entries=data.get("entries", []),
            extra_patterns=data.get("extra_patterns", []),
        )
