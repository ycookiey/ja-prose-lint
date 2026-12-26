from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

from ja_prose_lint.cli import main


@pytest.fixture
def doc(tmp_path):
    path = tmp_path / "doc.md"
    path.write_text("有頂点になった。か\u3099ある。\n", encoding="utf-8")
    return path


def test_selected_detector_only(doc, capsys):
    assert main([str(doc), "--detectors", "kanji_abusage"]) == 0
    findings = json.loads(capsys.readouterr().out)["findings"]
    assert [f["text"] for f in findings] == ["有頂点"]


@pytest.mark.parametrize("names", ["kanji_abusge", "kanji_abusage,typo"])
def test_unknown_detector_is_an_error(doc, names, capsys):
    with pytest.raises(SystemExit) as e:
        main([str(doc), "--detectors", names])
    assert e.value.code == 2
    assert "検出器が見つかりません" in capsys.readouterr().err


def test_empty_detector_list_is_an_error(doc, capsys):
    with pytest.raises(SystemExit) as e:
        main([str(doc), "--detectors", ","])
    assert e.value.code == 2
    assert "検出器の名前を指定してください" in capsys.readouterr().err


def test_unwritable_output_is_an_error(doc, tmp_path, capsys):
    output = tmp_path / "none" / "r.json"
    with pytest.raises(SystemExit) as e:
        main([str(doc), "--detectors", "kanji_abusage", "--output", str(output)])
    assert e.value.code == 2
    assert "ファイルに書き込めません" in capsys.readouterr().err


def test_missing_file_is_an_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as e:
        main([str(tmp_path / "none.md")])
    assert e.value.code == 2
    assert "ファイルが見つかりません" in capsys.readouterr().err


def test_file_that_is_not_utf8_is_an_error(tmp_path, capsys):
    path = tmp_path / "old.tex"
    path.write_bytes("有頂点の話。".encode("cp932"))
    with pytest.raises(SystemExit) as e:
        main([str(path)])
    assert e.value.code == 2
    assert "UTF-8ではありません" in capsys.readouterr().err


def test_byte_order_mark_is_not_content(tmp_path, capsys):
    path = tmp_path / "bom.md"
    path.write_text("---\ntitle: 有頂点\n---\n本文。\n", encoding="utf-8-sig")
    assert main([str(path), "--detectors", "kanji_abusage,invisible_chars"]) == 0
    assert json.loads(capsys.readouterr().out)["findings"] == []


def test_output_is_utf8_under_a_legacy_code_page(doc):
    env = {
        **os.environ,
        "PYTHONIOENCODING": "cp932",
        "PYTHONUTF8": "0",
        "PYTHONPATH": os.pathsep.join(sys.path),  # パッケージをインストールしていない環境でも動くように
    }
    r = subprocess.run(
        [sys.executable, "-m", "ja_prose_lint", str(doc)],
        capture_output=True,
        env=env,
    )
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout.decode("utf-8"))["findings"]


def test_help_is_utf8_under_a_legacy_code_page():
    env = {
        **os.environ,
        "PYTHONIOENCODING": "cp1252",
        "PYTHONUTF8": "0",
        "PYTHONPATH": os.pathsep.join(sys.path),
    }
    r = subprocess.run(
        [sys.executable, "-m", "ja_prose_lint", "--help"], capture_output=True, env=env
    )
    assert r.returncode == 0, r.stderr
    assert "検出器" in r.stdout.decode("utf-8")
