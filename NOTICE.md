# NOTICE

`ja-prose-lint`には、次の第三者のプロジェクトをもとにした辞書が含まれます。

| プロジェクト | ライセンス | 同梱する辞書 |
|--------------|------------|--------------|
| [textlint-rule-ja-no-redundant-expression](https://github.com/textlint-ja/textlint-rule-ja-no-redundant-expression) | MIT | `src/ja_prose_lint/data/dicts/redundant_expression.yaml` |
| [textlint-rule-ja-no-weak-phrase](https://github.com/textlint-ja/textlint-rule-ja-no-weak-phrase) | MIT | `src/ja_prose_lint/data/dicts/weak_phrase.yaml` |
| [textlint-rule-ja-no-abusage](https://github.com/textlint-ja/textlint-rule-ja-no-abusage) | MIT | `src/ja_prose_lint/data/dicts/kanji_abusage.yaml` |

`redundant_expression.yaml`と`weak_phrase.yaml`の`extra_patterns`は、このプロジェクトで追加した語句です。

## 著作権表示

- textlint-ja（MIT）: Copyright (c) 2016 azu
  - ライセンスの全文: `LICENSES/textlint-ja-MIT.txt`

## 辞書の更新

`scripts/sync_dicts.py`は、取得元の最新の辞書を読み込み、YAMLに変換します。取得元は、`kanji_abusage`がGitHubの`master`ブランチ、ほかの2つがnpmの最新のリリースです。

```bash
pip install -e ".[sync]"
python scripts/sync_dicts.py
```
