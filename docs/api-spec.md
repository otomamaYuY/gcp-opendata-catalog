# API仕様書

**準拠規格**: OpenAPI 3.1 (Markdown形式)
**バージョン**: 1.0.0
**Base URL**: `https://{your-domain}`
**対象読者**: API利用者、フロントエンド開発者

> FastAPIは `/docs` (Swagger UI) と `/openapi.json` を自動生成します。
> 本ドキュメントはオフライン参照・PRレビュー用の静的仕様書です。

---

## エンドポイント一覧

| Method | Path | 説明 |
|--------|------|------|
| GET | `/health` | ヘルスチェック |
| GET | `/` | カタログWebUI |
| GET | `/api/v1/datasets` | データセット一覧（フィルタ可能） |
| GET | `/api/v1/datasets/{id}` | データセット詳細 |

---

## GET `/health`

ロードバランサーのヘルスチェック用エンドポイント。

**レスポンス 200 OK**
```json
{"status": "ok"}
```

---

## GET `/api/v1/datasets`

登録済みデータセットの一覧を返す。クエリパラメータで絞り込み可能。

### クエリパラメータ

| パラメータ | 型 | 必須 | 説明 |
|-----------|---|------|------|
| `q` | string | No | タイトル・説明文への部分一致検索（大文字小文字区別なし） |
| `tags` | string[] | No | タグのANDフィルタ（複数指定可: `?tags=統計&tags=人口`） |
| `format` | string | No | ファイル形式フィルタ（`csv` / `xlsx` / `json`） |

### レスポンス 200 OK

```json
{
  "status": "success",
  "count": 7,
  "data": [
    {
      "id": "dataset-001",
      "title": "人口統計データ 2024年度",
      "description": "都道府県・市区町村別の人口・世帯数に関する年次統計データ。",
      "tags": ["人口", "統計", "都道府県"],
      "format": "csv",
      "file_name": "population_2024.csv",
      "file_size_mb": 12.5,
      "updated_at": "2024-12-01",
      "download_url": "https://storage.googleapis.com/YOUR_BUCKET/population_2024.csv"
    }
  ]
}
```

### 例: フィルタなし

```
GET /api/v1/datasets
→ 全データセットを返す
```

### 例: キーワード + 形式フィルタ

```
GET /api/v1/datasets?q=統計&format=csv
→ タイトルまたは説明に「統計」を含むCSVファイルのみ返す
```

---

## GET `/api/v1/datasets/{id}`

指定IDのデータセット詳細を返す。

### パスパラメータ

| パラメータ | 型 | 説明 |
|-----------|---|------|
| `id` | string | データセットID（例: `dataset-001`） |

### レスポンス 200 OK

Dataset オブジェクト（上記の `data[]` 要素と同形式）

### レスポンス 404 Not Found

```json
{"detail": "Dataset 'dataset-999' not found"}
```

---

## データモデル: Dataset

| フィールド | 型 | 説明 |
|-----------|---|------|
| `id` | string | 一意識別子（例: `dataset-001`） |
| `title` | string | データセット名称 |
| `description` | string | 詳細説明 |
| `tags` | string[] | 検索タグ |
| `format` | string | ファイル形式（`csv` / `xlsx` / `json`） |
| `file_name` | string | GCS上のファイル名 |
| `file_size_mb` | number | ファイルサイズ（MB） |
| `updated_at` | string | 最終更新日（ISO 8601: `YYYY-MM-DD`） |
| `download_url` | string | GCSダウンロードURL |

---

## エラーレスポンス

| HTTPステータス | 説明 |
|--------------|------|
| 404 | 指定IDのデータセットが存在しない |
| 422 | クエリパラメータのバリデーションエラー（FastAPI自動生成） |
| 429 | レートリミット超過（Cloud Armorが返却） |
| 403 | Cloud Armorによるブロック（スキャナーUA、IPブロック等） |

---

## Change Log

- 2026-04-07: 初版作成（`app/routers/datasets.py` と `app/main.py` から逆引き）
