from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from .md import MarkdownParser
from .tex import TeXParser

__all__ = ["TeXParser", "MarkdownParser", "parse_file"]


def parse_file(path: Path) -> List[Tuple[str, int, str]]:
    """ファイルを拡張子に応じて解析し、(ファイルのパス, 行番号, 本文)のリストを返す。

    `.md`はMarkdown、それ以外はLaTeXとして解析する。指定したファイルがUTF-8でなければ
    ValueErrorを送出する。`\\input`などで読み込むファイルなら、警告を出して読み飛ばす。
    """
    path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(f"ファイルが見つかりません: {path}")

    try:
        path.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        raise ValueError(f"ファイルの文字コードがUTF-8ではありません: {path}") from e

    suffix = path.suffix.lower()
    if suffix == ".md":
        parser = MarkdownParser(root_dir=path.parent)
    else:
        parser = TeXParser(root_dir=path.parent)

    return parser.parse_file(path, is_root=True)
