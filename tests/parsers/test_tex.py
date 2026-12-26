from __future__ import annotations

import tempfile
from pathlib import Path

from ja_prose_lint.parsers import parse_file


def _write_tex(content: str) -> Path:
    f = tempfile.NamedTemporaryFile("w", suffix=".tex", delete=False, encoding="utf-8")
    f.write(content)
    f.close()
    return Path(f.name)


def test_tex_parser_keeps_body_text():
    path = _write_tex(
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "\\section{タイトル}\n"
        "本文の段落だ。\n"
        "\\end{document}\n"
    )
    parsed = parse_file(path)
    full = "".join(text for _, _, text in parsed)
    assert "本文の段落" in full


def test_tex_parser_ignores_equation_env():
    path = _write_tex(
        "\\begin{document}\n"
        "通常の文。\n"
        "\\begin{equation}E = mc^2\\end{equation}\n"
        "別の文。\n"
        "\\end{document}\n"
    )
    parsed = parse_file(path)
    full = "".join(text for _, _, text in parsed)
    assert "通常の文" in full
    assert "別の文" in full
    assert "mc" not in full


def test_tex_parser_ignores_environment_in_comment():
    path = _write_tex("% \\begin{figure} は使わない\n本文。\n")
    assert [t for _, _, t in parse_file(path)] == ["本文。"]


def test_tex_parser_drops_environment_names():
    path = _write_tex(
        "\\begin{document}\n\\begin{itemize}\n\\item 項目。\n\\end{itemize}\n\\end{document}\n"
    )
    assert [t.strip() for _, _, t in parse_file(path)] == ["項目。"]


def test_tex_parser_keeps_text_after_escaped_percent():
    path = _write_tex("確率は90\\% である。% 注釈\n改行\\\\% 注釈\n")
    texts = [t for _, _, t in parse_file(path)]
    assert texts[0] == "確率は90% である。"
    assert "注釈" not in "".join(texts)
