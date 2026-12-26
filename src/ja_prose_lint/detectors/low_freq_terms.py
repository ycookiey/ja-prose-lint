from __future__ import annotations

from collections import Counter, defaultdict

from ..analyzer import TermAnalyzer
from ..core import Finding, Location, ParsedLine
from ..utils import make_location


class LowFreqTerms:
    """名詞が続く語句を、出現回数の少ない順に列挙する。同じ回数なら長い順。

    長い文書では、同じ概念を同じ表記で繰り返し書くことが多い。出現回数の少ない語句は、
    表記ゆれか、一度だけ使った造語の可能性がある。
    """

    name = "low_freq_terms"
    description = "名詞が2〜5語続く語句。出現回数の少ない順に、表記ゆれの候補として列挙"
    severity = "medium"

    def __init__(
        self,
        min_count: int = 1,
        max_count: int | None = None,
        min_n: int = 2,
        max_n: int = 5,
    ) -> None:
        self.min_count = min_count
        self.max_count = max_count
        self.min_n = min_n
        self.max_n = max_n
        self._analyzer = TermAnalyzer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        ngram_counts: Counter[tuple[str, ...]] = Counter()
        ngram_locations: dict[tuple[str, ...], list[Location]] = defaultdict(list)

        for file_path, line_no, text in parsed_lines:
            ngrams = self._analyzer.extract_ngrams(
                text, min_n=self.min_n, max_n=self.max_n
            )
            for ngram in ngrams:
                ngram_counts[ngram] += 1
                ngram_locations[ngram].append(
                    make_location(file_path, line_no, text)
                )

        # 長い語句に含まれる短い語句を、二重に数えないように差し引く
        sorted_terms = sorted(ngram_counts.keys(), key=len, reverse=True)
        for term in sorted_terms:
            term_count = ngram_counts[term]
            if term_count <= 0:
                continue
            term_len = len(term)
            if term_len <= self.min_n:
                continue
            term_locs = ngram_locations.get(term, [])
            for sub_len in range(term_len - 1, self.min_n - 1, -1):
                for i in range(term_len - sub_len + 1):
                    sub_term = term[i : i + sub_len]
                    if sub_term in ngram_counts:
                        ngram_counts[sub_term] -= term_count
                        if term_locs:
                            sub_locs = ngram_locations[sub_term]
                            for t_loc in term_locs:
                                for idx, s_loc in enumerate(sub_locs):
                                    if (
                                        s_loc.file == t_loc.file
                                        and s_loc.line == t_loc.line
                                    ):
                                        sub_locs.pop(idx)
                                        break

        findings: list[Finding] = []
        for term_tuple, count in ngram_counts.items():
            if count < self.min_count:
                continue
            if self.max_count is not None and count > self.max_count:
                continue
            term_str = "".join(term_tuple)
            if len(term_str) < 2:
                continue

            unique_locs: list[Location] = []
            seen: set[tuple[str, int]] = set()
            for loc in ngram_locations[term_tuple]:
                key = (loc.file, loc.line)
                if key not in seen:
                    seen.add(key)
                    unique_locs.append(loc)

            findings.append(
                Finding(
                    detector=self.name,
                    text=term_str,
                    locations=tuple(unique_locs[:5]),
                    count=count,
                    severity=self.severity,
                    extra={"length": len(term_str)},
                )
            )

        findings.sort(key=lambda f: (f.count, -len(f.text)))
        return findings
