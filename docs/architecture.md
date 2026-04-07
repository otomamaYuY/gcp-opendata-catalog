# システム設計書 (Software Design Description)

**準拠規格**: IEEE 1016 (lightweight)
**バージョン**: 1.0.0
**対象読者**: 開発者、インフラ担当

---

## 1. アーキテクチャ概要

```
Internet
    │
    ▼
┌─────────────────────────────────┐
│  Global Load Balancer (GCP)     │  ← 静的外部IP、HTTPS終端
│  + Cloud CDN                    │  ← キャッシュ（静的レスポンス）
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Cloud Armor WAF                │  ← レートリミット、スキャナーブロック
│                                 │    Log4Shell防御
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Cloud Run (FastAPI)            │  ← Ingress: LB Only
│  ┌───────────────────────────┐  │
│  │ main.py (lifespan)        │  │  startup: load metadata.json → memory
│  │ routers/datasets.py       │  │  GET /api/v1/datasets
│  │ services/catalog.py       │  │  In-memory search (pure functions)
│  │ templates/index.html      │  │  Web UI
│  └───────────────────────────┘  │
└────────────────┬────────────────┘
                 │  (file download links)
                 ▼
┌─────────────────────────────────┐
│  Cloud Storage (GCS)            │  ← public_access_prevention: enforced
│  ・CSV / XLSX / JSON files      │    versioning: enabled
└─────────────────────────────────┘
```

---

## 2. コンポーネント構成

### App Layer

| コンポーネント | ファイル | 責務 |
|-------------|---------|------|
| Entrypoint | `app/main.py` | FastAPI初期化、lifespan（起動時メタデータロード）、UI |
| API Router | `app/routers/datasets.py` | HTTPエンドポイント定義、リクエスト/レスポンス処理 |
| Catalog Service | `app/services/catalog.py` | 純粋関数によるインメモリ検索ロジック |
| Metadata Store | `app/data/metadata.json` | データセットメタデータ（起動時にメモリへロード） |
| UI Template | `app/templates/index.html` | Jinja2テンプレート（Webカタログ画面） |
| Styles | `app/static/style.css` | アクセシブルデザインCSS |

### Infrastructure Layer

| コンポーネント | Terraformファイル | GCPリソース |
|-------------|-----------------|------------|
| セキュリティ | `infra/security.tf` | `google_compute_security_policy` |
| コンピュート | `infra/compute.tf` | `google_cloud_run_v2_service` |
| ネットワーク | `infra/networking.tf` | Global LB, CDN, HTTPS証明書 |
| ストレージ | `infra/storage.tf` | `google_storage_bucket` |
| 変数・出力 | `infra/main.tf`, `infra/outputs.tf` | Provider設定、出力値 |

---

## 3. データフロー

### リクエスト処理フロー

```
1. ユーザー → HTTPS → Global LB（静的外部IP）
2. LB → Cloud CDN（キャッシュHIT時はここで返却）
3. CDN MISS → Cloud Armor WAF（脅威チェック）
4. 通過 → Cloud Run（Ingress: LB Only で直接アクセス不可）
5. FastAPI → services/catalog.py でインメモリ検索
6. レスポンス返却
```

### 起動時データロードフロー

```
Cloud Run コールドスタート
→ main.py lifespan() 実行
→ load_metadata("data/metadata.json")
→ メモリ上のリストに全データセットをロード
→ datasets_router.set_store(data) でルーターに注入
→ 以降の全リクエストはメモリから検索（DB接続なし）
```

---

## 4. 設計判断記録 (Architecture Decision Records)

### ADR-001: DB-lessアーキテクチャの採用

**決定**: RDBMSを使用しない。メタデータはJSONファイルで管理し、メモリ上で検索する。

**理由**:
- DB接続プールの上限問題を根本から排除
- コールドスタート時のDB接続レイテンシがない
- ステートレス設計によりスケールアウトが単純
- OSSテンプレートとしての導入障壁を最小化

**トレードオフ**: データセット数が数万件以上になると検索パフォーマンスが劣化する可能性。その場合は全文検索エンジン（Elasticsearch等）への移行を検討。

### ADR-002: IaC-Only脅威対応

**決定**: DDoS・不正アクセス等の脅威対応はすべてTerraform（`infra/security.tf`）経由で行う。GCPコンソール直接操作を禁止。

**理由**:
- 設定変更がコードとして記録される（監査証跡）
- レビュープロセスを通じた変更管理が可能
- 誤った設定変更のロールバックが容易

### ADR-003: Cloud RunのIngress制限

**決定**: Cloud Runのingressを`INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER`に設定し、LB経由以外のアクセスを全て遮断する。

**理由**:
- Cloud Armorは**LBを経由したリクエストにのみ**適用される
- Cloud RunのデフォルトURLへの直接アクセスはCloud Armorをバイパスする
- セキュリティポリシーの確実な適用を保証するため、この設定は必須

---

## Change Log

- 2026-04-07: 初版作成（既存コード・Terraformから設計を逆引き）
