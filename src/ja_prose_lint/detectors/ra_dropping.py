from __future__ import annotations

from ..core import Finding, ParsedLine
from ..utils import make_location


class RaDropping:
    """活用形の一覧と照合する。形態素解析は使わないので、一覧にない動詞や活用形は検出しない。"""

    name = "ra_dropping"
    description = "「見れる」などのら抜き言葉"
    severity = "low"

    PATTERNS = {
        "見れる", "見れない", "見れて", "見れた", "見れます",
        "食べれる", "食べれない", "食べれて", "食べれた", "食べれます",
        "来れる", "来れない", "来れて", "来れた", "来れます",
        "出れる", "出れない", "出れて", "出れた",
        "寝れる", "寝れない", "寝れて", "寝れた",
        "起きれる", "起きれない", "起きれて", "起きれた",
        "着れる", "着れない",
        "決めれる", "決めれない",
        "考えれる", "考えれない",
        "教えれる", "教えれない",
        "答えれる",
        "信じれる", "信じれない",
        "受けれる", "受けれない",
    }

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for term in self.PATTERNS:
                if term in text:
                    groups.setdefault(term, []).append(
                        make_location(file_path, line_no, text)
                    )
        return [
            Finding(
                detector=self.name,
                text=term,
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={},
            )
            for term, locs in groups.items()
        ]
