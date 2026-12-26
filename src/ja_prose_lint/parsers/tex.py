from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import List, Set, Tuple

logger = logging.getLogger(__name__)


class TeXParser:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        # 直前のバックスラッシュが偶数個の「%」はコメントの開始、奇数個なら文字としての「%」
        self.comment_pattern = re.compile(r"(?<!\\)((?:\\\\)*)%.*$")
        self.ignore_env_pattern = re.compile(
            r"\\begin\{(equation|figure|table|lstlisting|luacode\*?)\}.*?\\end\{\1\}",
            re.DOTALL,
        )

    def clean_text(self, text: str) -> str:
        lines = []
        for line in text.splitlines():
            line = self.comment_pattern.sub(r"\1", line)
            lines.append(line)
        text = "\n".join(lines)
        text = self.ignore_env_pattern.sub("", text)
        text = re.sub(r"\[.*?\]", "", text)
        text = re.sub(
            r"\\(label|ref|cite|eqref|usepackage|documentclass|input|include|"
            r"bibliographystyle|bibliography|includegraphics)\{.*?\}",
            " ",
            text,
        )
        text = re.sub(r"\\(begin|end)\{.*?\}", " ", text)
        text = re.sub(
            r"\\(section|subsection|subsubsection|chapter|caption|textbf|textit)\{(.*?)\}",
            r"\2",
            text,
        )
        text = re.sub(r"\\[a-zA-Z]+", " ", text)
        text = re.sub(r"\\([%&_#$])", r"\1", text)
        text = text.replace("{", " ").replace("}", " ").replace("[", " ").replace("]", " ")
        return text

    def parse_file(
        self,
        filepath: Path,
        visited: Set[Path] | None = None,
        is_root: bool = False,
    ) -> List[Tuple[str, int, str]]:
        if visited is None:
            visited = set()

        filepath = filepath.resolve()
        if filepath in visited:
            return []
        visited.add(filepath)

        if not filepath.exists():
            logger.warning("ファイルが見つかりません: %s", filepath)
            return []

        try:
            content = filepath.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            logger.warning("文字コードがUTF-8ではないため、読み込めません: %s", filepath)
            return []

        if is_root and "\\begin{document}" in content:
            pre_content, post_content = content.split("\\begin{document}", 1)
            content = "\n" * pre_content.count("\n") + post_content

        input_pattern = re.compile(r"\\(?:input|include)\{(.*?)\}")
        lines = content.splitlines()
        results: List[Tuple[str, int, str]] = []

        in_ignore_env = False
        ignore_env_end_tag = ""

        for i, line in enumerate(lines, 1):
            if in_ignore_env:
                if ignore_env_end_tag in line:
                    in_ignore_env = False
                continue

            line_no_comment = self.comment_pattern.sub(r"\1", line)
            env_match = re.match(
                r".*\\begin\{(equation|figure|table|lstlisting|luacode\*?)\}",
                line_no_comment,
            )
            if env_match:
                end_tag = f"\\end{{{env_match.group(1)}}}"
                if end_tag not in line_no_comment:
                    in_ignore_env = True
                    ignore_env_end_tag = end_tag
                continue

            matches = input_pattern.findall(line_no_comment)
            for include_path_str in matches:
                if not include_path_str.lower().endswith(".tex"):
                    include_path_str += ".tex"
                candidate = filepath.parent / include_path_str
                if not candidate.exists():
                    candidate = self.root_dir / include_path_str
                if candidate.exists():
                    results.extend(self.parse_file(candidate, visited))
                else:
                    places = dict.fromkeys([str(filepath.parent), str(self.root_dir)])
                    logger.warning(
                        "\\inputまたは\\includeのファイルが見つかりません: %s（探した場所: %s）",
                        include_path_str,
                        "、".join(places),
                    )

            clean_line = self.clean_text(line)
            if clean_line.strip():
                results.append((str(filepath), i, clean_line))

        return results
