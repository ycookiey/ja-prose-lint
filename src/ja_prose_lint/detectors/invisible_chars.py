from __future__ import annotations

from ..core import Finding, ParsedLine
from ..utils import make_location


class InvisibleChars:
    """コピーと貼り付けで混入しやすい文字を指摘する。

    macOSのPDFからコピーした濁点の結合文字や、康熙部首などは、通常の文字と見た目が同じでも、
    検索や比較で一致しない。
    """

    name = "invisible_chars"
    description = "濁点・半濁点の結合文字、ゼロ幅文字、制御文字、康熙部首"
    severity = "high"

    _NFD_VOICING = frozenset([0x3099, 0x309A])
    _ZERO_WIDTH = frozenset([0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF])
    _CONTROL = frozenset(
        list(range(0x01, 0x09))
        + [0x0B, 0x0C]
        + list(range(0x0E, 0x20))
        + [0x7F]
    )
    _KANGXI_RADICALS = frozenset(range(0x2F00, 0x2FD6))
    _ALL = _NFD_VOICING | _ZERO_WIDTH | _CONTROL | _KANGXI_RADICALS

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        groups: dict[str, list] = {}
        for file_path, line_no, text in parsed_lines:
            for pos, ch in enumerate(text):
                if ord(ch) in self._ALL:
                    groups.setdefault(ch, []).append(
                        make_location(file_path, line_no, text, position=pos)
                    )
        return [
            Finding(
                detector=self.name,
                text=f"U+{ord(ch):04X}",
                locations=tuple(locs),
                count=len(locs),
                severity=self.severity,
                extra={"char": ch, "codepoint": ord(ch)},
            )
            for ch, locs in groups.items()
        ]
