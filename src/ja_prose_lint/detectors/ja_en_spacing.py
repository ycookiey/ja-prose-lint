from __future__ import annotations

import re

from ..core import Finding, Location, ParsedLine
from ..utils import make_location


class JaEnSpacing:
    name = "ja_en_spacing"
    description = "日本語と英数字の間に、空白がある箇所とない箇所の混在"
    severity = "low"

    _JA = r"[一-龯々ぁ-んァ-ヶー]"
    _EN = r"[A-Za-z0-9]"
    _JA_EN = re.compile(rf"{_JA}{_EN}")
    _EN_JA = re.compile(rf"{_EN}{_JA}")
    _JA_SP_EN = re.compile(rf"{_JA} +{_EN}")
    _EN_SP_JA = re.compile(rf"{_EN} +{_JA}")

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        no_space_locs: list[Location] = []
        with_space_locs: list[Location] = []
        no_space_count = 0
        with_space_count = 0
        for file_path, line_no, text in parsed_lines:
            no_space_hits = len(self._JA_EN.findall(text)) + len(self._EN_JA.findall(text))
            with_space_hits = len(self._JA_SP_EN.findall(text)) + len(self._EN_SP_JA.findall(text))
            if no_space_hits:
                no_space_count += no_space_hits
                if len(no_space_locs) < 5:
                    no_space_locs.append(make_location(file_path, line_no, text))
            if with_space_hits:
                with_space_count += with_space_hits
                if len(with_space_locs) < 5:
                    with_space_locs.append(make_location(file_path, line_no, text))
        if no_space_count > 0 and with_space_count > 0:
            return [
                Finding(
                    detector=self.name,
                    text="日本語と英数字の間の空白の有無が混在",
                    locations=tuple(no_space_locs + with_space_locs),
                    count=no_space_count + with_space_count,
                    severity=self.severity,
                    extra={
                        "no_space": no_space_count,
                        "with_space": with_space_count,
                    },
                )
            ]
        return []
