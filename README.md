# SubSearch

インターネット上の情報を自律的に検索・収集・要約する縮小版DeepResearchエージェント。LLM（Ollama）と検索（SearXNG）をループし、質問への回答と根拠となる事実を出力する。

## 要件

- Python 3.10+
- Ollama（ローカルまたは別マシン）で LLM が動いていること
- SearXNG（自前）が起動していること

## セットアップ

```bash
# 仮想環境と依存
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt

# 設定（.env.example をコピーして編集）
copy .env.example .env
```

## 環境変数

| 変数 | 説明 | 例 |
|------|------|-----|
| `OLLAMA_BASE_URL` | Ollama の URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | 使用モデル | `qwen3:4b` |
| `SEARXNG_BASE_URL` | SearXNG の URL | `http://127.0.0.1:8080` |
| `SEARXNG_TOKEN` | Bearer 認証（任意） | |
| `SEARXNG_USER` / `SEARXNG_PASSWORD` | Basic 認証（任意） | |
| `SUBSEARCH_MAX_ITERATIONS` | 検索ループの上限 | `5` |

`.env` に書くと `python-dotenv` で読み込まれる。

## 使い方

### CLI

```bash
python main.py 調べたいこと
# 引数なしの場合は main.py 内のデフォルトテーマで実行
```

実行中は Planner / Researcher / Analyst / Reporter の進捗が表示され、最後に **report**（質問への回答文）と **final_report**（JSON）が出力される。

### 他から呼び出す

```python
from subsearch import run

result = run("日本の首相は誰ですか？")
# result は final_report の辞書（target, report, facts, search_queries, iterations）
# 進捗を出したくない場合は run("...", verbose=False)
print(result["report"])
```

## 出力

- **report**: facts から LLM が生成した 1 本の回答・レポート文
- **final_report (JSON)**: `target`, `report`, `facts`, `search_queries`, `iterations` を含む
