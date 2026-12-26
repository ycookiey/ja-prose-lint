#!/usr/bin/env python3
"""同梱する辞書を、取得元の最新の内容で更新する。

`src/ja_prose_lint/data/dicts/`の辞書を書き換える。

使い方:
    python scripts/sync_dicts.py                     # すべての辞書
    python scripts/sync_dicts.py --only weak_phrase  # 1つだけ

依存パッケージ:
    pip install -e ".[sync]"
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

import esprima
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DICTS_DIR = REPO_ROOT / "src" / "ja_prose_lint" / "data" / "dicts"


def fetch_text(url: str) -> str:
    with urllib.request.urlopen(url) as resp:
        return resp.read().decode("utf-8")


def fetch_json(url: str) -> dict:
    with urllib.request.urlopen(url) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_npm_package(package_name: str) -> tuple[Path, str]:
    """npmの最新のtarballを一時ディレクトリに展開し、(パッケージのディレクトリ, バージョン)を返す。

    取得する2つのパッケージのtarballは、最上位が`package/`になっている。
    """
    meta = fetch_json(f"https://registry.npmjs.org/{package_name}/latest")
    version = meta.get("version", "unknown")
    tarball_url = meta["dist"]["tarball"]
    tmp_root = Path(tempfile.mkdtemp(prefix="japrose_npm_"))
    with urllib.request.urlopen(tarball_url) as resp:
        data = resp.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        tar.extractall(tmp_root, filter="data")
    return tmp_root / "package", version


def _node_to_py(node, scope: dict):
    """esprimaのASTのノードを、Pythonの値に変換する。

    `scope`は、最上位で宣言された変数の名前と値の対応。`surface_form: punctuations`のような
    変数の参照を、その値に置き換える。関数と、値の分からない変数は捨てる。
    """
    t = node.type
    if t == "ArrayExpression":
        out = []
        for el in node.elements:
            if el is None:
                continue
            v = _node_to_py(el, scope)
            if v is _DROP:
                continue
            out.append(v)
        return out
    if t == "ObjectExpression":
        out = {}
        for prop in node.properties:
            key_node = prop.key
            if key_node.type == "Identifier":
                key = key_node.name
            elif key_node.type == "Literal":
                key = key_node.value
            else:
                continue
            v = _node_to_py(prop.value, scope)
            if v is _DROP:
                continue
            out[key] = v
        return out
    if t == "Literal":
        return node.value
    if t == "Identifier":
        if node.name in scope:
            return scope[node.name]
        return _DROP
    if t == "AssignmentExpression":
        # var x = exports.x = <リテラル>
        return _node_to_py(node.right, scope)
    if t == "TemplateLiteral" and not node.expressions:
        return node.quasis[0].value.cooked
    if t == "MemberExpression":
        return _DROP
    if t in {
        "FunctionExpression",
        "ArrowFunctionExpression",
        "FunctionDeclaration",
    }:
        return _DROP
    if t == "UnaryExpression" and node.operator == "-":
        inner = _node_to_py(node.argument, scope)
        if isinstance(inner, (int, float)):
            return -inner
    return _DROP


_DROP = object()


def _build_scope(program) -> dict:
    """最上位の`var 名前 = <リテラル>`を読み、変数の名前と値の対応を作る。"""
    scope: dict = {}
    for stmt in program.body:
        if stmt.type != "VariableDeclaration":
            continue
        for decl in stmt.declarations:
            if not getattr(decl, "id", None) or decl.id.type != "Identifier":
                continue
            if decl.init is None:
                continue
            value = _node_to_py(decl.init, scope)
            if value is _DROP:
                continue
            scope[decl.id.name] = value
    return scope


def extract_array(js_source: str, var_name: str) -> list:
    """JavaScriptのソースから、最上位の`var <var_name> = [...]`の配列を返す。"""
    tree = esprima.parseScript(js_source, tolerant=True)
    scope = _build_scope(tree)
    if var_name not in scope:
        raise ValueError(f"変数`{var_name}`が見つかりません")
    value = scope[var_name]
    if not isinstance(value, list):
        raise ValueError(f"変数`{var_name}`が配列ではありません")
    return value


def slim_token(tok: dict) -> dict:
    keep = (
        "surface_form",
        "pos",
        "pos_detail_1",
        "pos_detail_2",
        "pos_detail_3",
        "conjugated_type",
        "conjugated_form",
        "basic_form",
        "reading",
        "pronunciation",
    )
    out: dict = {}
    for k in keep:
        v = tok.get(k)
        if v is None or v == "*":
            continue
        out[k] = v
    if tok.get("_skippable"):
        out["_skippable"] = True
    if tok.get("_capture"):
        out["_capture"] = tok["_capture"]
    return out


def _load_existing_extra_patterns(path: Path) -> list:
    """既存のYAMLの`extra_patterns`を返す。ファイルや項目がないか、YAMLとして読めなければ空のリスト。"""
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except yaml.YAMLError:
        return []
    extras = data.get("extra_patterns", [])
    return extras if isinstance(extras, list) else []


def _write_morpheme_yaml(
    out: Path,
    *,
    header_lines: list[str],
    entries: list[dict],
) -> int:
    extras = _load_existing_extra_patterns(out)
    with open(out, "w", encoding="utf-8") as f:
        for line in header_lines:
            f.write(line if line.endswith("\n") else line + "\n")
        f.write("\n")
        yaml.dump(
            {"entries": entries},
            f,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False,
        )
        if extras:
            f.write(
                "\n# ja-prose-lintで追加した語句。取得元の辞書にはない。\n"
            )
            f.write("# scripts/sync_dicts.pyで更新しても残る。\n")
            yaml.dump(
                {"extra_patterns": extras},
                f,
                allow_unicode=True,
                default_flow_style=False,
                sort_keys=False,
            )
    return len(entries) + len(extras)


def sync_kanji_abusage() -> int:
    url = "https://raw.githubusercontent.com/textlint-ja/textlint-rule-ja-no-abusage/master/dict/prh.yml"
    upstream = fetch_text(url)
    data = yaml.safe_load(upstream) or {}
    patterns = []
    for rule in data.get("rules", []):
        expected = rule.get("expected", "")
        # prhの形式では、`pattern`と`patterns`のどちらにも、文字列かリストを指定できる
        p_field = rule.get("patterns")
        if p_field in (None, ""):
            p_field = rule.get("pattern", "")
        p_list = [p_field] if isinstance(p_field, str) else (p_field or [])
        for p in p_list:
            if not isinstance(p, str) or not p:
                continue
            if p.startswith("/") and p.endswith("/") and len(p) > 2:
                pattern = p[1:-1]
            else:
                pattern = re.escape(p)
            patterns.append(
                {
                    "pattern": pattern,
                    "suggestion": expected,
                    "note": rule.get("prh", "") or "",
                }
            )
    out = DICTS_DIR / "kanji_abusage.yaml"
    with open(out, "w", encoding="utf-8") as f:
        f.write("# 語句の誤用の辞書\n")
        f.write("# 出典: textlint-rule-ja-no-abusage (MIT, (c) azu)\n")
        f.write(f"# 取得元: {url}\n")
        f.write("# scripts/sync_dicts.pyで生成\n\n")
        yaml.dump(
            {"patterns": patterns},
            f,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False,
        )
    return len(patterns)


def sync_weak_phrase() -> int:
    pkg_dir, version = fetch_npm_package("textlint-rule-ja-no-weak-phrase")
    src_path = pkg_dir / "lib" / "dict.js"
    js_source = src_path.read_text(encoding="utf-8")
    raw = extract_array(js_source, "_default")
    entries = []
    for i, item in enumerate(raw):
        entries.append(
            {
                "id": f"weak_phrase_{i + 1}",
                "message": item.get("message", ""),
                "tokens": [slim_token(t) for t in item.get("tokens", [])],
            }
        )
    out = DICTS_DIR / "weak_phrase.yaml"
    return _write_morpheme_yaml(
        out,
        header_lines=[
            "# 弱い表現の辞書（morpheme-matchの形式）",
            "# 出典: textlint-rule-ja-no-weak-phrase (MIT, (c) azu)",
            f"# 取得元: npm textlint-rule-ja-no-weak-phrase@{version} (package/lib/dict.js)",
            "# scripts/sync_dicts.pyで生成",
        ],
        entries=entries,
    )


def sync_redundant_expression() -> int:
    pkg_dir, version = fetch_npm_package("textlint-rule-ja-no-redundant-expression")
    src_path = pkg_dir / "lib" / "dictionary.js"
    js_source = src_path.read_text(encoding="utf-8")
    raw = extract_array(js_source, "Dictionary")
    entries = []
    for item in raw:
        if item.get("disabled"):
            continue
        entries.append(
            {
                "id": item.get("id", ""),
                "message": item.get("message", ""),
                "tokens": [slim_token(t) for t in item.get("tokens", [])],
            }
        )
    out = DICTS_DIR / "redundant_expression.yaml"
    return _write_morpheme_yaml(
        out,
        header_lines=[
            "# 冗長な表現の辞書（morpheme-matchの形式）",
            "# 出典: textlint-rule-ja-no-redundant-expression (MIT, (c) azu)",
            f"# 取得元: npm textlint-rule-ja-no-redundant-expression@{version} (package/lib/dictionary.js)",
            "# scripts/sync_dicts.pyで生成",
        ],
        entries=entries,
    )


SYNCERS = {
    "kanji_abusage": sync_kanji_abusage,
    "weak_phrase": sync_weak_phrase,
    "redundant_expression": sync_redundant_expression,
}


def main() -> int:
    p = argparse.ArgumentParser(description="同梱する辞書を、取得元の最新の内容で更新する。")
    p.add_argument(
        "--only",
        choices=sorted(SYNCERS),
        help="指定した辞書だけを更新する（既定: すべて）",
    )
    args = p.parse_args()

    targets = [args.only] if args.only else list(SYNCERS)
    for name in targets:
        print(f"{name}を更新しています", flush=True)
        try:
            n = SYNCERS[name]()
            print(f"  {n}件")
        except Exception as exc:
            print(f"  更新できませんでした: {exc}", file=sys.stderr)
            return 1
    print("更新しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
