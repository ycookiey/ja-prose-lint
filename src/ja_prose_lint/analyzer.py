from __future__ import annotations

import re
from typing import List, Tuple

from .utils import get_tokenizer


class TermAnalyzer:
    def __init__(self) -> None:
        self.tokenizer = get_tokenizer()

    def extract_ngrams(
        self, text: str, min_n: int = 2, max_n: int = 5
    ) -> List[Tuple[str, ...]]:
        """名詞だけが連続するN-gramを返す。"""
        tokens: list[str | None] = []
        for token in self.tokenizer.tokenize(text):
            pos = token.part_of_speech.split(",")[0]
            if pos == "名詞":
                tokens.append(token.surface)
            else:
                tokens.append(None)

        ngrams: list[Tuple[str, ...]] = []
        for n in range(min_n, max_n + 1):
            for i in range(len(tokens) - n + 1):
                chunk = tokens[i : i + n]
                if None in chunk:
                    continue
                ngrams.append(tuple(chunk))  # type: ignore[arg-type]
        return ngrams

    def extract_all_ngrams(
        self, text: str, min_n: int = 3, max_n: int = 8
    ) -> List[Tuple[str, ...]]:
        """品詞を問わず、記号と空白で区切ったN-gramを返す。"""
        tokens: list[str | None] = []
        for token in self.tokenizer.tokenize(text):
            pos = token.part_of_speech.split(",")[0]
            if pos in ("記号", "BOS/EOS"):
                tokens.append(None)
                continue
            if not token.surface.strip():
                tokens.append(None)
                continue
            tokens.append(token.surface)

        ngrams: list[Tuple[str, ...]] = []
        for n in range(min_n, max_n + 1):
            for i in range(len(tokens) - n + 1):
                chunk = tokens[i : i + n]
                if None in chunk:
                    continue
                ngrams.append(tuple(chunk))  # type: ignore[arg-type]
        return ngrams

    def extract_char_ngrams(
        self, text: str, min_n: int = 10, max_n: int = 30
    ) -> List[str]:
        """文字のN-gramを返す。句読点は残し、前後の空白は除く。"""
        if not text:
            return []
        text = text.strip()
        ngrams: list[str] = []
        length = len(text)
        for n in range(min_n, max_n + 1):
            for i in range(length - n + 1):
                ngrams.append(text[i : i + n])
        return ngrams

    def is_contentless(self, text: str) -> bool:
        """助詞・助動詞・記号だけの文字列ならTrueを返す。"""
        if not text.strip():
            return True
        has_content = False
        for token in self.tokenizer.tokenize(text):
            pos = token.part_of_speech.split(",")[0]
            if pos in ("助詞", "記号", "BOS/EOS", "助動詞"):
                continue
            if not any(c.isalnum() for c in token.surface) and not re.search(
                r"[一-龯々ぁ-んァ-ヶ]", token.surface
            ):
                continue
            has_content = True
            break
        return not has_content
