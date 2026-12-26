from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from ..analyzer import TermAnalyzer
from ..core import Finding, Location, ParsedLine
from ..utils import make_location


HARD_LIMIT = 80


class RepeatedPhrases:
    """まとめられる可能性のある、同じ文字列の繰り返しを指摘する。

    `max_n`文字の文字列にも繰り返しがあれば、`hard_limit`文字まで範囲を広げて調べ直す。
    """

    name = "repeated_phrases"
    description = "8文字以上の同じ文字列の繰り返し"
    severity = "low"

    def __init__(
        self,
        min_count: int = 2,
        min_n: int = 8,
        max_n: int = 30,
        hard_limit: int = HARD_LIMIT,
    ) -> None:
        self.min_count = min_count
        self.min_n = min_n
        self.max_n = max_n
        self.hard_limit = hard_limit
        self._analyzer = TermAnalyzer()

    def detect(self, parsed_lines: list[ParsedLine]) -> list[Finding]:
        current_max_n = self.max_n
        ngram_counts: Counter[str] = Counter()
        ngram_locations: dict[str, list[Location]] = defaultdict(list)

        while True:
            ngram_counts.clear()
            ngram_locations.clear()
            for file_path, line_no, text in parsed_lines:
                ngrams = self._analyzer.extract_char_ngrams(
                    text, min_n=self.min_n, max_n=current_max_n
                )
                for ngram in ngrams:
                    ngram_counts[ngram] += 1
                    ngram_locations[ngram].append(
                        make_location(file_path, line_no, text)
                    )
            hit_limit = any(
                len(ngram) == current_max_n and count >= self.min_count
                for ngram, count in ngram_counts.items()
            )
            if hit_limit and current_max_n < self.hard_limit:
                current_max_n = min(current_max_n + 10, self.hard_limit)
                continue
            break

        original_counts = ngram_counts.copy()
        excluded: set[str] = set()
        sorted_ngrams = sorted(ngram_counts.keys(), key=len, reverse=True)
        for term in sorted_ngrams:
            term_count = original_counts[term]
            if term_count < self.min_count:
                continue
            if term in excluded:
                continue
            term_len = len(term)
            if term_len <= self.min_n:
                continue
            for sub_len in range(term_len - 1, self.min_n - 1, -1):
                for i in range(term_len - sub_len + 1):
                    sub_term = term[i : i + sub_len]
                    if sub_term in ngram_counts:
                        sub_count = original_counts[sub_term]
                        if sub_count == term_count:
                            excluded.add(sub_term)
                        else:
                            ngram_counts[sub_term] -= term_count

        initial: list[dict[str, Any]] = []
        for ngram, count in ngram_counts.items():
            if ngram in excluded:
                continue
            if count < self.min_count:
                continue
            if len(ngram) < self.min_n:
                continue
            unique_locs: list[Location] = []
            seen: set[tuple[str, int]] = set()
            for loc in ngram_locations[ngram]:
                key = (loc.file, loc.line)
                if key not in seen:
                    seen.add(key)
                    unique_locs.append(loc)
            initial.append(
                {
                    "phrase": ngram,
                    "count": count,
                    "locations": unique_locs[:10],
                    "loc_key": frozenset(
                        (loc.file, loc.line) for loc in unique_locs
                    ),
                }
            )

        # 出現する行がすべて同じ文字列は、最も長いものだけを残す
        by_loc: dict[frozenset[tuple[str, int]], list[dict[str, Any]]] = defaultdict(list)
        for item in initial:
            by_loc[item["loc_key"]].append(item)

        final: list[Finding] = []
        for items in by_loc.values():
            longest = max(items, key=lambda x: len(x["phrase"]))
            phrase = longest["phrase"]
            count = longest["count"]
            locs = longest["locations"]
            final.append(
                Finding(
                    detector=self.name,
                    text=phrase,
                    locations=tuple(locs),
                    count=count,
                    severity=self.severity,
                    extra={
                        "length": len(phrase),
                        "reduction": (count - 1) * len(phrase),
                        "is_contentless": self._analyzer.is_contentless(phrase),
                    },
                )
            )

        final.sort(key=lambda f: (-f.count, -len(f.text)))
        return final
