from __future__ import annotations

import tempfile
from pathlib import Path

from ja_prose_lint.parsers import parse_file


def _write_md(content: str) -> Path:
    f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
    f.write(content)
    f.close()
    return Path(f.name)


def test_md_parser_keeps_body_text():
    path = _write_md("# タイトル\n\n本文の段落だ。\n")
    parsed = parse_file(path)
    full = "".join(text for _, _, text in parsed)
    assert "本文の段落" in full
    assert "タイトル" in full


def test_md_parser_strips_code_blocks():
    path = _write_md(
        "本文。\n\n"
        "```python\n"
        "print('hi')\n"
        "```\n\n"
        "別の本文。\n"
    )
    parsed = parse_file(path)
    full = "".join(text for _, _, text in parsed)
    assert "本文" in full
    assert "別の本文" in full
    assert "print" not in full


def test_md_parser_skips_front_matter_and_keeps_line_numbers():
    path = _write_md("---\ntitle: 前書き\n---\n\n本文。\n\n---\n\n続き。\n")
    parsed = parse_file(path)
    assert [(n, t) for _, n, t in parsed if "。" in t] == [(5, "本文。"), (9, "続き。")]
    assert "前書き" not in "".join(t for _, _, t in parsed)


def test_md_parser_keeps_text_after_a_leading_rule():
    """閉じていない`---`は水平線で、フロントマターではない。"""
    path = _write_md("---\n\n本文。\n")
    assert "本文。" in [t for _, _, t in parse_file(path)]


def test_md_parser_strips_inline_code():
    path = _write_md("使い方は `code` を呼ぶ。")
    parsed = parse_file(path)
    full = "".join(text for _, _, text in parsed)
    assert "使い方" in full
    assert "code" not in full
