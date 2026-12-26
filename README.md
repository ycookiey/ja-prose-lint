# ja-prose-lint

LaTeXとMarkdownの日本語の文章を校正するコマンドラインツールです。誤字、文体の混在、表記ゆれ、冗長な表現などを28種類の検出器で検出し、結果をJSONで出力します。

## 特徴

- Pythonだけで動作し、MeCabやNode.jsは不要です。依存パッケージは[Janome](https://github.com/mocobeta/janome)とPyYAMLです。
- LaTeXでは、`\input`と`\include`で読み込むファイルも校正します。プリアンブル、コメント、`equation`・`figure`・`table`・`lstlisting`・`luacode`環境は対象外です。
- Markdownでは、YAMLフロントマター、```` ``` ````で囲んだコードブロック、インラインコード、HTMLタグは対象外です。
- 冗長な表現、弱い表現、語句の誤用の検出には、[textlint-ja](https://github.com/textlint-ja)のルールの辞書を使用しています。冗長な表現と弱い表現には、独自に追加した語句も含まれます。

## インストール

Python 3.10以降が必要です。

```bash
pip install git+https://github.com/ycookiey/ja-prose-lint.git
```

## 使い方

### コマンドライン

```bash
ja-prose-lint paper.tex                       # 結果を標準出力に表示
ja-prose-lint paper.tex --output result.json  # 結果をファイルに保存
ja-prose-lint paper.tex --detectors pos_errors,redundant_expression  # 検出器を指定
ja-prose-lint --list-detectors                # 検出器の一覧
```

`ja-prose-lint`コマンドが見つからない場合は、`python -m ja_prose_lint`でも実行できます。

拡張子が`.md`のファイルはMarkdown、それ以外のファイルはLaTeXとして読み込みます。文字コードはUTF-8だけに対応しています。

終了コードは、指摘の有無にかかわらず0です。指定したファイルや検出器が存在しない場合、指定したファイルの文字コードがUTF-8でない場合、結果を保存できない場合は2です。`\input`や`\include`のファイルを読み込めない場合は、警告を表示して残りを校正し、0を返します。

長い文書では時間がかかります。`--detectors`で検出器を絞ると短くなります。

出力例:

```json
{
  "input_file": "doc.md",
  "stats": { "total_findings": 1 },
  "findings": [
    {
      "detector": "kanji_abusage",
      "text": "例外を補足",
      "count": 1,
      "severity": "medium",
      "extra": { "suggestion": "例外を捕捉", "note": "" },
      "locations": [
        { "file": "/path/to/doc.md", "file_name": "doc.md", "line": 1, "context": "例外を補足する処理を書く。", "extra": {} }
      ]
    }
  ]
}
```

`count`は件数です。`locations`は、件数が多いと一部だけを出力します。`extra`の内容は検出器によって異なり、修正候補や文の長さなどが入ります。

### Python API

```python
from pathlib import Path
from ja_prose_lint import Pipeline, default_pipeline, parse_file
from ja_prose_lint.detectors import LowFreqTerms, POSErrors

parsed = parse_file(Path("paper.tex"))
findings = default_pipeline().run(parsed)   # すべての検出器を実行

for f in findings:
    loc = f.locations[0]
    print(f"[{f.severity}] {f.detector}: {f.text} ({loc.file_name}:{loc.line})")

# 検出器を選び、しきい値を変更
findings = Pipeline([LowFreqTerms(min_count=1, max_count=3), POSErrors()]).run(parsed)
```

## 検出器

| 名前 | 重要度 | 検出する内容 |
|------|--------|--------------|
| `low_freq_terms` | medium | 名詞が2〜5語続く語句。出現回数の少ない順に、表記ゆれの候補として列挙 |
| `repeated_phrases` | low | 8文字以上の同じ文字列の繰り返し |
| `pos_errors` | high | 接続詞・句点・読点・接頭詞の連続と、同じ種類の助詞の連続。接頭詞の重要度は`medium` |
| `doubled_no` | medium | 名詞を3つ以上の「の」でつないだ語句 |
| `sentence_length` | medium | 100文字を超える文 |
| `nominalization` | low | 「こと」「もの」「ため」を合わせて2回以上使った文 |
| `mixed_style` | medium | 「だ・である」と「です・ます」の混在 |
| `deep_modifier` | low | 「使う人」「青い空」のように、基本形の動詞・形容詞の直後に名詞がある箇所が3つ以上の文 |
| `bracket_consistency` | low | 「」と『』、()と（）、【】と［］、「、」と「，」、「。」と「．」の混在 |
| `notation_variance` | low | 1文字の追加・削除・置換だけが異なる、4文字以上のカタカナ語の組 |
| `redundant_expression` | low | 「することができる」などの冗長な表現（辞書） |
| `long_sentence_no_comma` | medium | 読点のない60文字以上の文 |
| `max_comma` | low | 読点が4つ以上ある文 |
| `punctuation_bracket` | low | 閉じ括弧の直前の句点 |
| `continuous_kanji` | low | 7文字以上続く漢字 |
| `number_mixed` | low | 半角の算用数字と漢数字の混在 |
| `unmatched_bracket` | high | 行の中で対応が取れていない括弧 |
| `hankaku_kana` | medium | 半角カタカナと、半角の句読点・かぎ括弧・中点 |
| `invisible_chars` | high | 濁点・半濁点の結合文字、ゼロ幅文字、制御文字、康熙部首 |
| `full_width_marks` | low | 全角の感嘆符と疑問符 |
| `ra_dropping` | low | 「見れる」などのら抜き言葉（一覧にある語形だけ） |
| `double_negative` | low | 「ないわけではない」などの二重否定（一覧にある語形だけ） |
| `doubled_ga` | medium | 接続助詞の「が」を2回以上使った文 |
| `successive_word` | medium | 同じ語の連続。1文字の語、助詞、助動詞、記号は除く |
| `weak_phrase` | low | 「かもしれない」などの弱い表現（辞書） |
| `ja_en_spacing` | low | 日本語と英数字の間に、空白がある箇所とない箇所の混在 |
| `katakana_end_hyphen` | low | 「コンピュータ」と「コンピューター」のような、末尾の長音記号の有無の混在 |
| `kanji_abusage` | medium | 「例外を補足」「論戦を張る」などの語句の誤用（辞書） |

## 制限事項

- 文は「。」「．」と行末で区切ります。2行にわたる文は、2つの文として校正します。
- LaTeXでは、`figure*`・`align`・`verbatim`などの環境、`$ $`や`\[ \]`の数式、`\cref`や`\url`などのコマンドの引数も本文として校正します。対象外の環境と同じ行にある本文は校正しません。`\emph{}`などのコマンドの前後は、空白があるものとして扱います。
- Markdownでは、`~~~`で囲んだコードブロックと、字下げによるコードブロックも本文として校正します。
- `low_freq_terms`は、出現回数の多い語句も出力します。Python APIの`min_count`と`max_count`で、出現回数の範囲を指定できます。
- `pos_errors`は、「へと」などの正しい組み合わせや、インラインコードの前後の助詞も検出することがあります。
- `doubled_no`は、「評価指標」のように複数の名詞に分かれる語が途中にあると、検出しないことや、語の途中から検出することがあります。
- `mixed_style`は、文末以外の語でも判定します。「必要なら実行してください」や「読んだ本を返してください」も「だ・である」と数えます。「示す」と「示します」の混在は検出しません。
- `unmatched_bracket`は、開き括弧と閉じ括弧が別の行にあると、対応が取れていても検出します。
- `weak_phrase`が検出する活用形は、textlint-jaの辞書と同じです。「思う」と「思います」は検出し、「思った」は検出しません。また、「かもしれません」は、前の語によっては検出できません。

## アンインストール

```bash
pip uninstall ja-prose-lint
```

## 開発

```bash
git clone https://github.com/ycookiey/ja-prose-lint.git
cd ja-prose-lint
pip install -e ".[dev]"
pytest
python -m build
```

## ライセンス

MITライセンスです。同梱の辞書は、MITライセンスのtextlint-jaのルールをもとにしています。詳細は[NOTICE.md](NOTICE.md)と[LICENSES/](LICENSES/)を参照してください。
