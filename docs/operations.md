# 運用設計書

**準拠規格**: ITIL (lightweight)
**バージョン**: 1.0.0
**対象読者**: 運用担当、オンコール対応者

---

## 1. サービスレベル目標

| 指標 | 目標値 | 実現手段 |
|------|--------|---------|
| 可用性 | 99.9%以上 | Cloud Run（自動再起動）、Global LB（ヘルスチェック） |
| レスポンスタイム（P95） | < 500ms | インメモリ検索、Cloud CDNキャッシュ |
| スケーリング | 0〜10インスタンス | Cloud Run自動スケール |
| CDNキャッシュTTL | 3600秒（デフォルト） | `infra/networking.tf` の `default_ttl` |

---

## 2. デプロイ手順

### 2.1 フルデプロイ（初回 / インフラ変更時）

```bash
make deploy-all
# 内部: terraform apply → gcloud run deploy
```

**前提条件**:
- `gcloud auth login` 済み
- `gcloud config set project YOUR_PROJECT_ID` 済み
- `infra/terraform.tfvars` に `project_id`, `app_image` 等を設定済み

### 2.2 アプリのみ更新（コードのみ変更時）

```bash
make deploy-app
# 内部: gcloud run deploy opendata-provider-app --source app/
```

### 2.3 インフラのみ更新（Terraform変更時）

```bash
make deploy-infra
# 内部: terraform plan && terraform apply -auto-approve
```

### 2.4 デプロイ確認

```bash
make verify-lb
# LBのIPを取得し、/health エンドポイントをcurlで確認
```

### 2.5 ロールバック手順

```bash
# アプリのロールバック: 直前のリビジョンを有効化
gcloud run services update-traffic opendata-provider-app \
  --to-revisions=PREV_REVISION=100 \
  --region=asia-northeast1

# インフラのロールバック: git revert → make deploy-infra
git revert HEAD
make deploy-infra
```

---

## 3. モニタリング

### 3.1 リクエストログ

Cloud Runのリクエストログは自動収集される（Cloud Logging）。

**ログ確認**:
```bash
gcloud logging read "resource.type=cloud_run_revision" --limit=50
```

### 3.2 バックエンドサービスログ

LBのアクセスログは100%サンプリング（`infra/networking.tf` の `log_config.sample_rate = 1.0`）。

### 3.3 ヘルスチェック

```bash
make verify-lb
# または
curl -s -o /dev/null -w "%{http_code}" http://LB_IP/health
# → 200 が正常
```

---

## 4. 障害対応フロー

### 4.1 サービス停止・応答なし

```
1. make verify-lb で HTTP ステータス確認
2. GCP Console → Cloud Run → ログ確認（エラーメッセージ特定）
3. アプリエラー → コード修正 → make deploy-app
4. インフラエラー → infra/ 修正 → make deploy-infra
```

### 4.2 DDoS / 異常トラフィック検知

```
1. infra/security.tf のレートリミットを強化（count を下げる）
2. 攻撃元IPを確認 → IP ブロックルールを追加
3. make deploy-infra で反映
詳細手順は docs/security.md セクション 3 を参照
```

### 4.3 データセット追加・更新

```
1. GCS にファイルをアップロード
2. app/data/metadata.json にエントリ追加
3. make deploy-app でアプリ再デプロイ（メタデータ再ロード）
詳細は docs/data-schema.md セクション 3 を参照
```

---

## 5. 定期メンテナンス

| 作業 | 頻度 | 手順 |
|------|------|------|
| Pythonパッケージ更新 | 月次 | `pip list --outdated` → `requirements.txt` 更新 → `make test` |
| Terraform provider更新 | 四半期 | `infra/main.tf` の `required_providers` バージョン更新 → `make deploy-infra` |
| pre-commitフック更新 | 月次 | `.pre-commit-config.yaml` の `rev` 更新 → `pre-commit autoupdate` |
| Cloud Armorルール見直し | 月次 | ログを確認し、誤検知・未検知を評価 → `infra/security.tf` 調整 |

---

## 6. 環境変数・設定一覧

| 変数 | 場所 | 説明 |
|------|------|------|
| `project_id` | `infra/terraform.tfvars` | GCPプロジェクトID |
| `region` | `infra/main.tf` | デプロイリージョン（デフォルト: `asia-northeast1`） |
| `app_image` | `infra/terraform.tfvars` | Cloud RunのコンテナイメージURI |
| `domain` | `infra/terraform.tfvars` | カスタムドメイン（空の場合HTTPのみ） |

---

## Change Log

- 2026-04-07: 初版作成（`Makefile`, `infra/networking.tf`, `infra/compute.tf` から逆引き）
