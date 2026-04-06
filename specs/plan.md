# Implementation Plan

## Phase 1: Infra & Security ✅ COMPLETE

### Deliverables
- [x] `infra/main.tf` → `infra/main.tf` + `storage.tf` + `security.tf` + `compute.tf` + `networking.tf` + `outputs.tf`
- [x] GCS バケット (CSV ストレージ)
- [x] Cloud Armor (レートリミット 100req/min/IP + スキャナーブロック)
- [x] Cloud Run (Python, port 8080, LB ingress only)
- [x] Global Load Balancer + Serverless NEG
- [x] Cloud CDN (CACHE_ALL_STATIC, TTL=3600s)
- [x] 静的グローバル IP 予約
- [x] HTTPS 対応 (Managed SSL, conditional on `var.domain`)
- [x] HTTP→HTTPS リダイレクト (conditional)

## Phase 2: App Implementation ✅ COMPLETE

### Deliverables
- [x] `app/services/catalog.py` — 純粋関数の検索ロジック (search_datasets, find_by_id, load_metadata)
- [x] `app/routers/datasets.py` — GET /api/v1/datasets, GET /api/v1/datasets/{id}
- [x] `app/main.py` — FastAPI + lifespan + Jinja2 + /health
- [x] `app/data/metadata.json` — 7件の日本語データセット
- [x] `app/templates/index.html` — アクセシブルな UI
- [x] `app/static/style.css` — モダンなスタイルシート
- [x] `app/tests/` — 30 tests, 100% pass (pytest)
- [x] TDD: test_catalog.py (16 unit tests) + test_api.py (12 integration tests)

## Phase 3: Deploy & Load Balancer Integration ✅ COMPLETE

### Deliverables
- [x] Cloud Run ingress: `INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER`
- [x] `make deploy-app` に `--ingress internal-and-cloud-load-balancing` フラグ追加
- [x] `make deploy-all` (deploy-infra + deploy-app)
- [x] `make verify-lb` (LB ヘルスチェック検証)
- [x] HTTPS Forwarding Rule + Managed SSL Certificate (conditional)
- [x] HTTP→HTTPS リダイレクト

## Phase 4: AI Development Optimization (Current)

### Deliverables
- [x] `.claude/settings.local.json` — PostToolUse Hook (ruff + terraform fmt 自動実行)
- [x] `.github/workflows/ci.yml` — npm/npx 依存除去、Python 3.12
- [x] `specs/` — SDD protocol スケルトン作成
- [x] `.pre-commit-config.yaml` — バージョン更新
- [x] `CLAUDE.md` — 運用セクション追加

## Future Considerations

- [ ] `infra/monitoring.tf` — Cloud Monitoring アラートポリシー + Slack 通知
- [ ] `infra/terraform.tfvars.example` — 変数設定のサンプルファイル
- [ ] `app/data/metadata.json` → 実データに差し替え (Phase 3 デプロイ後)
- [ ] カスタムドメイン設定 (`var.domain` に実ドメインを設定)
- [ ] GCS 署名付き URL の実装 (大容量ファイルの安全なダウンロード)
