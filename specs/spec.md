# Specification: Open Data Catalog (大容量CSV等配信システム)

**Status**: Phase 1-3 Complete
**Last Updated**: 2026-04-07
**Created by**: Claude Code (AI-Driven Development)

---

## Overview

汎用オープンデータカタログの OSS テンプレート。大容量 CSV 等のファイルを公共ユーザーに対して安全・高速・24/7 配信する。AI 駆動開発に最適化された設計。

## Functional Requirements

### FR-01: データセット一覧・検索
- 全データセットの一覧を表示 (GET `/api/v1/datasets`)
- キーワード検索 (title + description の部分一致)
- タグ AND フィルタ
- ファイル形式フィルタ (csv, xlsx, json)

### FR-02: データセット詳細
- 個別データセットの詳細取得 (GET `/api/v1/datasets/{id}`)
- 存在しない ID は 404

### FR-03: ダウンロード
- GCS 上の実ファイルへのダウンロード URL を返す
- ダウンロードリンクは metadata.json に定義

### FR-04: Web UI
- モダン・高アクセシビリティなカタログポータル
- 検索フォーム (キーワード + タグ + 形式フィルタ)
- レスポンシブデザイン

### FR-05: ヘルスチェック
- GET `/health` → `{"status": "ok"}`
- Global Load Balancer のヘルスチェックに使用

## Non-Functional Requirements

### NFR-01: セキュリティ
- Cloud Armor: レートリミット (100 req/min/IP)、スキャナー UA ブロック
- Cloud Run Ingress: LB 経由のみ許可 (`INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER`)
- pre-commit: gitleaks、detect-private-key
- HTTPS: ドメイン設定時は自動で Managed SSL 証明書

### NFR-02: パフォーマンス
- DB レス・インメモリ検索 (Python リスト内包表記)
- Cloud CDN: 静的コンテンツ 1 時間 TTL
- Cloud Run: 0-10 インスタンス自動スケール

### NFR-03: 可観測性
- Cloud Logging: 全リクエスト記録 (sample_rate=1.0)
- Terraform outputs: LB IP、Cloud Run URL、公開 URL

### NFR-04: 可搬性
- Terraform で全インフラを IaC 管理
- `terraform plan` で変更を事前確認
- `make deploy-all` でインフラ + アプリを一括デプロイ

## Architecture

```
Internet → Static IP (Google Cloud)
  → Global Load Balancer (Cloud Armor WAF + Cloud CDN)
    → Serverless NEG → Cloud Run (Python/FastAPI, port 8080)
                         └─ Reads: data/metadata.json (in-memory)
                         └─ Links to: GCS bucket (CSV files)
```

## Data Model

`app/data/metadata.json` のスキーマ:

```json
{
  "id": "string (unique)",
  "title": "string",
  "description": "string",
  "tags": ["string"],
  "format": "csv | xlsx | json",
  "file_name": "string",
  "file_size_mb": "number",
  "updated_at": "YYYY-MM-DD",
  "download_url": "https://storage.googleapis.com/{bucket}/{file}"
}
```
