from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import List, Set, Tuple

logger = logging.getLogger(__name__)


class MarkdownParser:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir

    def clean_text(self, text: str) -> str:
        text = re.sub(r"```[\s\S]*?```", "", text)
        text = re.sub(r"`[^`]*`", "", text)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"!\[(.*?)\]\(.*?\)", r"\1", text)
        text = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", text)
        text = re.sub(r"^#+\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"(\*\*|__)(.*?)\1", r"\2", text)
        text = re.sub(r"(\*|_)(.*?)\1", r"\2", text)
        text = re.sub(r"^>\s+", "", text, flags=re.MULTILINE)
        return text

    @staticmethod
    def _front_matter_length(lines: List[str]) -> int:
        """先頭のYAMLフロントマターの行数を返す。なければ0。"""
        if not lines or lines[0].rstrip() != "---":
            return 0
        for i, line in enumerate(lines[1:], 1):
            if line.rstrip() in ("---", "..."):
                return i + 1
        return 0

    def parse_file(
        self,
        filepath: Path,
        visited: Set[Path] | None = None,
        is_root: bool = False,
    ) -> List[Tuple[str, int, str]]:
        filepath = filepath.resolve()
        if not filepath.exists():
            logger.warning("ファイルが見つかりません: %s", filepath)
            return []

        try:
            content = filepath.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            logger.warning("文字コードがUTF-8ではないため、読み込めません: %s", filepath)
            return []

        lines = content.splitlines()
        results: List[Tuple[str, int, str]] = []
        in_code_block = False
        body_start = self._front_matter_length(lines)

        for i, line in enumerate(lines[body_start:], body_start + 1):
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            clean_line = self.clean_text(line)
            if clean_line.strip():
                results.append((str(filepath), i, clean_line))

        return results
