from __future__ import annotations

from ..core import Finding, ParsedLine
from ..utils import make_location


class UnmatchedBracket:
    name = "unmatched_bracket"
    description = "行の中で対応が取れていない括弧"
    severity = "high"

    _PAIRS: dict[str, str] = {
        "「": "」",
        "『": "』",
        "(": ")",
        "（": "）",
        "【": "】",
        "［": "］",
        "[": "]",
    }

    @classmethod
    def _openers(cls) -> set[str]:
        return set(cls._PAIRS.keys())

    @classmethod
    def _closers(cls) -> set[str]:
        return set(cls._PAIRS.values())

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        openers = self._openers()
        closers = self._closers()
        for file_path, line_no, text in parsed_lines:
            stack: list[tuple[str, int]] = []
            for i, ch in enumerate(text):
                if ch in openers:
                    stack.append((ch, i))
                elif ch in closers:
                    if stack and self._PAIRS[stack[-1][0]] == ch:
                        stack.pop()
                    elif stack:
                        opener, pos = stack.pop()
                        findings.append(
                            Finding(
                                detector=self.name,
                                text=f"{opener}を{ch}で閉じている",
                                locations=(
                                    make_location(
                                        file_path,
                                        line_no,
                                        text,
                                        opener=opener,
                                        opener_pos=pos,
                                        closer=ch,
                                        closer_pos=i,
                                    ),
                                ),
                                count=1,
                                severity=self.severity,
                                extra={
                                    "opener": opener,
                                    "closer": ch,
                                    "reason": "mismatched",
                                },
                            )
                        )
                    else:
                        findings.append(
                            Finding(
                                detector=self.name,
                                text=ch,
                                locations=(
                                    make_location(
                                        file_path,
                                        line_no,
                                        text,
                                        closer=ch,
                                        closer_pos=i,
                                    ),
                                ),
                                count=1,
                                severity=self.severity,
                                extra={"closer": ch, "reason": "no_opener"},
                            )
                        )
            for opener, pos in stack:
                findings.append(
                    Finding(
                        detector=self.name,
                        text=opener,
                        locations=(
                            make_location(
                                file_path,
                                line_no,
                                text,
                                opener=opener,
                                opener_pos=pos,
                            ),
                        ),
                        count=1,
                        severity=self.severity,
                        extra={"opener": opener, "reason": "no_closer"},
                    )
                )
        return findings
