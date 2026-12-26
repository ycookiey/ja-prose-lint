from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import Finding
from .parsers import parse_file
from .pipeline import Pipeline, default_pipeline
from .registry import list_detectors


def _finding_to_dict(f: Finding) -> dict:
    return {
        "detector": f.detector,
        "text": f.text,
        "count": f.count,
        "severity": f.severity,
        "extra": dict(f.extra),
        "locations": [
            {
                "file": loc.file,
                "file_name": loc.file_name,
                "line": loc.line,
                "context": loc.context,
                "extra": dict(loc.extra),
            }
            for loc in f.locations
        ],
    }


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            # UTF-8以外のコードページでは、出力できない文字がある
            stream.reconfigure(encoding="utf-8", errors=stream.errors)

    p = argparse.ArgumentParser(
        prog="ja-prose-lint",
        description="LaTeXとMarkdownの日本語の文章を校正する。",
    )
    p.add_argument("input_file", nargs="?", type=Path, help="校正する.texファイルか.mdファイル")
    p.add_argument(
        "--detectors",
        help="実行する検出器の名前。複数はコンマで区切る（既定: すべて）",
    )
    p.add_argument(
        "--output",
        type=Path,
        help="JSONを書き込むファイル（既定: 標準出力）",
    )
    p.add_argument(
        "--list-detectors",
        action="store_true",
        help="検出器の一覧を表示して終了する",
    )
    args = p.parse_args(argv)

    if args.list_detectors:
        for meta in list_detectors():
            print(f"{meta.name:<28} [{meta.severity:<6}] {meta.description}")
        return 0

    if args.input_file is None:
        p.error("input_fileを指定してください")

    if not args.input_file.is_file():
        p.error(f"ファイルが見つかりません: {args.input_file}")

    if args.detectors is not None:
        wanted = {n.strip() for n in args.detectors.split(",") if n.strip()}
        metas = list_detectors()
        unknown = sorted(wanted - {m.name for m in metas})
        if not wanted:
            p.error("検出器の名前を指定してください")
        if unknown:
            p.error(
                f"検出器が見つかりません: {', '.join(unknown)}。"
                "名前は--list-detectorsで確認できます"
            )
        pipeline = Pipeline([m.cls() for m in metas if m.name in wanted])
    else:
        pipeline = default_pipeline()

    try:
        parsed = parse_file(args.input_file)
    except ValueError as e:
        p.error(str(e))

    findings = pipeline.run(parsed)
    payload = {
        "input_file": str(args.input_file),
        "stats": {"total_findings": len(findings)},
        "findings": [_finding_to_dict(f) for f in findings],
    }
    out = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        try:
            args.output.write_text(out, encoding="utf-8")
        except OSError as e:
            p.error(f"ファイルに書き込めません: {args.output} ({e.strerror})")
        print(f"{len(findings)}件の指摘を{args.output}に書き込みました", file=sys.stderr)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
