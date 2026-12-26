from __future__ import annotations

from importlib import resources
from typing import Any

import yaml


def load_dict(name: str) -> dict[str, Any]:
    """`data/dicts/`の辞書を名前で読み込む。

    ファイルがなければ空のdictを返す。辞書がなくても検出器を初期化できるようにするため。
    """
    try:
        ref = resources.files("ja_prose_lint.data.dicts").joinpath(f"{name}.yaml")
        if not ref.is_file():
            return {}
        return yaml.safe_load(ref.read_text(encoding="utf-8")) or {}
    except (FileNotFoundError, AttributeError):
        return {}
