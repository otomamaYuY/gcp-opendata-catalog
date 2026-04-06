# TODO: Current Status

**Updated**: 2026-04-07
**Current Phase**: Phase 4 (AI Development Optimization) — In Progress

---

## Active Tasks

- [ ] `infra/` — `terraform init` + `terraform plan` でリソース確認 (Terraform PATH 設定後)
- [ ] 実 GCP プロジェクトへ `make deploy-all` でデプロイ
- [ ] `make verify-lb` で LB 経由のヘルスチェック確認

## Completed (Phase 1-3)

- [x] GCS バケット (Terraform)
- [x] Cloud Armor セキュリティポリシー (レートリミット + スキャナーブロック)
- [x] Cloud Run サービス定義 (ingress: LB only)
- [x] Global Load Balancer + Cloud CDN
- [x] 静的外部 IP 予約
- [x] HTTPS / HTTP→HTTPS リダイレクト (conditional)
- [x] FastAPI アプリ実装 (DB レス・インメモリ検索)
- [x] 7件の日本語サンプルデータセット
- [x] pytest 30 tests — 100% pass
- [x] Jinja2 テンプレート UI (アクセシブル)
- [x] Makefile: deploy-all, verify-lb
- [x] infra/ ファイル分割 (main, storage, security, compute, networking, outputs)
- [x] CI: npm 依存除去、Python 3.12

## Backlog

- [ ] Cloud Monitoring アラートポリシー (`infra/monitoring.tf`)
- [ ] `terraform.tfvars.example` 作成
- [ ] 実データセットへの差し替え
- [ ] GCS 署名付き URL によるセキュアダウンロード実装
- [ ] カスタムドメイン設定
