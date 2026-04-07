# Open Data Catalog — OSS Template

大容量 CSV 等のオープンデータを安全・高速・低コストで配信するための OSS テンプレート。
**DB レス・サーバーレス**設計により、小規模チーム (Solo + AI) での 24/7 運用を実現する。

## Architecture

```
Internet → Cloud Armor (WAF + Rate Limit)
         → Global Load Balancer + Cloud CDN
           → Cloud Run (Python/FastAPI, stateless)
               └─ In-memory search of metadata.json
               └─ Download links → GCS (CSV files)
```

## Prerequisites — Local Development Environment

開発に参加するには以下のツールがローカルに必要です。

### Required

| Tool | Version | Purpose | Install |
|------|---------|---------|---------|
| **Python** | 3.12+ | アプリ開発・テスト実行 | [python.org](https://www.python.org/downloads/) |
| **Terraform** | 1.6+ | インフラ管理 (IaC) | [developer.hashicorp.com](https://developer.hashicorp.com/terraform/install) |
| **Google Cloud CLI** (`gcloud`) | 最新版 | Cloud Run デプロイ・GCP 認証 | [cloud.google.com/sdk](https://cloud.google.com/sdk/docs/install) |
| **Git** | 2.x+ | バージョン管理・pre-commit フック | [git-scm.com](https://git-scm.com/) |
| **pre-commit** | 3.6+ | コミット前の自動セキュリティ検査 | `pip install pre-commit` |
| **tflint** | 最新版 | Terraform 静的解析 (pre-commit hook) | [github.com/terraform-linters/tflint](https://github.com/terraform-linters/tflint#installation) |

### Installed Automatically via `make install-dev`

以下は `make install-dev` で自動インストールされます (手動導入不要)。

| Tool | Purpose |
|------|---------|
| `ruff` | Python フォーマッター・リンター |
| `pytest` / `httpx` | テストフレームワーク |
| `fastapi` / `uvicorn` / `jinja2` | アプリケーション本体 |

### Optional (Recommended)

| Tool | Purpose |
|------|---------|
| **Claude Code** | AI 駆動開発 (`.claude/` 設定済み) |
| **Docker** | Cloud Run イメージのローカルビルド検証 |

## Quick Start

```bash
# 1. リポジトリ取得
git clone <repo-url>
cd open-data-catalog

# 2. 開発環境セットアップ (Python 依存 + pre-commit フック)
make install-dev

# 3. ローカル動作確認
make dev-app
# → http://localhost:8000 でカタログ UI が起動

# 4. テスト実行
make test

# 5. コード品質チェック
make format   # ruff format + terraform fmt
make lint     # pre-commit 全フック実行 (gitleaks 等)
```

## Infrastructure Deployment

```bash
# GCP 認証
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID

# Terraform 初期化 (初回のみ)
make init-infra

# インフラ構築 + アプリデプロイ
export TF_VAR_project_id="your-project-id"
export TF_VAR_domain="opendata.example.com"  # HTTPS 有効化 (省略可)
make deploy-all

# デプロイ検証
make verify-lb
```

## Daily Operations

| コマンド | 説明 |
|---------|------|
| `make dev-app` | ローカル開発サーバー起動 |
| `make test` | pytest 実行 |
| `make format` | 自動フォーマット |
| `make lint` | セキュリティ検査 (gitleaks 等) |
| `make get-diff` | コード差分 + terraform plan |
| `make deploy-infra` | インフラのみ更新 |
| `make deploy-app` | アプリのみ更新 |
| `make deploy-all` | インフラ + アプリを一括デプロイ |
| `make verify-lb` | LB 経由ヘルスチェック |

## Threat Response

攻撃・異常アクセス発生時は **GCP Console を操作しない**。`infra/security.tf` を編集して `make deploy-infra` で対応する。

```hcl
# infra/security.tf に追記 (priority < 1000 で既存ルールより優先)
rule {
  action   = "deny(403)"
  priority = 100
  match {
    versioned_expr = "SRC_IPS_V1"
    config { src_ip_ranges = ["攻撃元IP/32"] }
  }
  description = "Block attacker - incident YYYY-MM-DD"
}
```

## Project Structure

```
.
├── infra/
│   ├── main.tf                    # Provider + variables
│   ├── storage.tf                 # GCS bucket
│   ├── security.tf                # Cloud Armor ← 脅威対応時はここを編集
│   ├── compute.tf                 # Cloud Run + IAM
│   ├── networking.tf              # LB + CDN + HTTPS
│   ├── outputs.tf                 # Terraform outputs
│   └── terraform.tfvars.example  # 設定値テンプレート (コピーして利用)
├── app/
│   ├── main.py          # FastAPI エントリポイント
│   ├── services/        # 純粋関数の検索ロジック
│   ├── routers/         # API エンドポイント
│   ├── templates/       # Jinja2 HTML テンプレート
│   ├── static/          # CSS
│   ├── data/            # metadata.json (データセット定義)
│   └── tests/           # pytest (30 tests)
├── docs/                # プロダクトドキュメント (要件/設計/API/運用)
├── specs/               # AI 向け仕様・計画・進捗 (SDD)
├── scripts/             # Claude Code フックスクリプト
├── .claude/             # Claude Code 設定・スキル定義
├── .github/workflows/   # CI/CD (GitHub Actions)
├── .pre-commit-config.yaml
└── Makefile
```

## CI/CD

GitHub Actions により `main` ブランチへの push / PR で自動実行:

- **Python**: `ruff format --check` + `ruff check` + `pytest`
- **Terraform**: `terraform fmt -check` + `terraform init` + `terraform validate`

## License

MIT
