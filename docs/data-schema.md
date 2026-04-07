# データカタログ仕様

**バージョン**: 1.0.0
**対象読者**: データ管理者、開発者

---

## 1. metadata.json スキーマ

**ファイルパス**: `app/data/metadata.json`
**形式**: JSON配列（`Dataset[]`）

### Dataset オブジェクト

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "title", "description", "tags", "format", "file_name", "file_size_mb", "updated_at", "download_url"],
    "properties": {
      "id": {
        "type": "string",
        "pattern": "^dataset-[0-9]{3,}$",
        "description": "一意識別子。形式: dataset-001, dataset-002, ..."
      },
      "title": {
        "type": "string",
        "minLength": 1,
        "description": "データセット名称（日本語可）"
      },
      "description": {
        "type": "string",
        "minLength": 1,
        "description": "詳細説明（日本語可）"
      },
      "tags": {
        "type": "array",
        "items": {"type": "string"},
        "minItems": 1,
        "description": "検索タグ（日本語可）。AND検索に使用"
      },
      "format": {
        "type": "string",
        "enum": ["csv", "xlsx", "json"],
        "description": "ファイル形式"
      },
      "file_name": {
        "type": "string",
        "description": "GCS上のファイル名（例: population_2024.csv）"
      },
      "file_size_mb": {
        "type": "number",
        "minimum": 0,
        "description": "ファイルサイズ（MB単位）"
      },
      "updated_at": {
        "type": "string",
        "format": "date",
        "description": "最終更新日（ISO 8601: YYYY-MM-DD）"
      },
      "download_url": {
        "type": "string",
        "format": "uri",
        "description": "GCS上のダウンロードURL"
      }
    }
  }
}
```

---

## 2. 現在登録済みデータセット（7件）

| ID | タイトル | 形式 | サイズ |
|----|---------|------|--------|
| dataset-001 | 人口統計データ 2024年度 | csv | 12.5 MB |
| dataset-002 | 気象観測データ 2023年 | csv | 45.0 MB |
| dataset-003 | 予算執行状況レポート 2024年度 | xlsx | 3.2 MB |
| dataset-004 | 交通事故統計データ 2023年 | csv | 8.7 MB |
| dataset-005 | 土地利用現況調査データ | csv | 22.1 MB |
| dataset-006 | 医療施設調査 2023年度 | xlsx | 5.4 MB |
| dataset-007 | エネルギー消費統計 2022年度 | json | 1.8 MB |

---

## 3. データセット追加手順

### Step 1: GCSへファイルをアップロード

```bash
gcloud storage cp ./your_file.csv gs://${PROJECT_ID}-opendata-csv-storage/
```

### Step 2: metadata.json にエントリを追加

`app/data/metadata.json` の配列末尾に以下の形式で追加:

```json
{
  "id": "dataset-008",
  "title": "データセット名称",
  "description": "詳細説明（検索対象になります）",
  "tags": ["タグ1", "タグ2"],
  "format": "csv",
  "file_name": "your_file.csv",
  "file_size_mb": 10.0,
  "updated_at": "2026-04-07",
  "download_url": "https://storage.googleapis.com/YOUR_BUCKET/your_file.csv"
}
```

**注意事項**:
- `id` は既存IDと重複しないこと（`dataset-NNN` 形式を推奨）
- `format` は `csv` / `xlsx` / `json` のいずれか
- `download_url` の `YOUR_BUCKET` を実際のバケット名に置き換えること

### Step 3: アプリを再デプロイ（または再起動）

メタデータは起動時にのみロードされるため、変更反映にはアプリの再起動が必要:

```bash
make deploy-app
```

---

## 4. バリデーション

`app/services/catalog.py` の `load_metadata()` はJSONをそのままロードする（スキーマバリデーションなし）。将来的に `jsonschema` ライブラリによるバリデーションを追加する場合は、`FR-03` の要件を参照のこと。

---

## Change Log

- 2026-04-07: 初版作成（`app/data/metadata.json` から逆引き）
