from __future__ import annotations

from ..core import Finding, ParsedLine
from ..utils import get_tokenizer, make_location


class DoubledNo:
    name = "doubled_no"
    description = "名詞を3つ以上の「の」でつないだ語句"
    severity = "medium"

    def __init__(self, min_chain: int = 3) -> None:
        self.min_chain = min_chain
        self._tokenizer = get_tokenizer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        findings: list[Finding] = []
        for file_path, line_no, text in parsed_lines:
            tokens = list(self._tokenizer.tokenize(text))
            i = 0
            while i < len(tokens) - 1:
                chain_count = 0
                j = i
                while (
                    j + 1 < len(tokens)
                    and tokens[j].part_of_speech.startswith("名詞")
                    and tokens[j + 1].surface == "の"
                    and tokens[j + 1].part_of_speech.startswith("助詞")
                ):
                    chain_count += 1
                    j += 2
                if chain_count >= self.min_chain and j < len(tokens):
                    phrase_end = j if tokens[j].part_of_speech.startswith("名詞") else j - 1
                    phrase = "".join(t.surface for t in tokens[i : phrase_end + 1])
                    findings.append(
                        Finding(
                            detector=self.name,
                            text=phrase,
                            locations=(
                                make_location(file_path, line_no, text, no_count=chain_count),
                            ),
                            count=1,
                            severity=self.severity,
                            extra={"no_count": chain_count},
                        )
                    )
                    i = j + 1
                else:
                    i += 1
        return findings
