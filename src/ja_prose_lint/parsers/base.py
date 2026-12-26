from __future__ import annotations

from pathlib import Path
from typing import List, Protocol, Set, Tuple, runtime_checkable


@runtime_checkable
class Parser(Protocol):
    def parse_file(
        self,
        filepath: Path,
        visited: Set[Path] | None = None,
        is_root: bool = False,
    ) -> List[Tuple[str, int, str]]:
        """(ファイルのパス, 行番号, 本文)のリストを返す。"""
        ...
