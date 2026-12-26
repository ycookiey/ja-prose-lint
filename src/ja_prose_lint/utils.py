from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from janome.tokenizer import Tokenizer

from .core import Location


@lru_cache(maxsize=1)
def get_tokenizer() -> Tokenizer:
    """共有のTokenizerを返す。辞書の読み込みに時間がかかるため、1つを使い回す。"""
    return Tokenizer()


def make_location(
    file_path: str,
    line_no: int,
    context: str,
    **extra: Any,
) -> Location:
    return Location(
        file=file_path,
        file_name=Path(file_path).name,
        line=line_no,
        context=context,
        extra=dict(extra),
    )
