# セキュリティ設計書

**準拠規格**: ISO 27001 Annex A (lightweight)
**バージョン**: 1.0.0
**対象読者**: セキュリティ監査担当、インフラ担当

---

## 1. 脅威モデル

| 脅威 | 分類 | 想定される影響 |
|------|------|--------------|
| DDoS攻撃 | 可用性 | サービス停止、コスト増大 |
| 脆弱性スキャナー | 偵察 | 攻撃ベクター探索 |
| Log4Shell (CVE-2021-44228) | 悪用 | RCE（リモートコード実行） |
| 秘密情報のコードへの混入 | 機密性 | 認証情報漏洩 |
| GCSへの直接パブリックアクセス | 機密性 | ファイルの意図しない公開 |
| Cloud Runへの直接アクセス | 整合性 | Cloud Armorのバイパス |

---

## 2. セキュリティコントロール一覧

### A. ネットワーク層（Cloud Armor WAF）

**ファイル**: `infra/security.tf`

| ルール | 優先度 | アクション | 対象脅威 |
|--------|--------|-----------|---------|
| レートリミット | 1000 | throttle (429) | DDoS / 高頻度アクセス |
| Log4Shell防御 | 1500 | deny(403) | CVE-2021-44228 |
| スキャナーUAブロック | 2000 | deny(403) | nikto, sqlmap, nmap, masscan, zgrab |
| デフォルト許可 | 2147483647 | allow | 正当トラフィック |

**現在のレートリミット設定**:
- 閾値: 100リクエスト / 60秒 / IP
- 超過時: HTTP 429を返却

### B. アクセス制御（Cloud Run Ingress）

**ファイル**: `infra/compute.tf`

- `ingress = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"` — LB経由以外のアクセスを完全遮断
- Cloud RunのデフォルトURL（`*.run.app`）は使用不可
- **重要**: この設定がCloud Armorが機能するための前提条件

### C. ストレージ保護（GCS）

**ファイル**: `infra/storage.tf`

| 設定 | 値 | 目的 |
|------|---|------|
| `public_access_prevention` | `enforced` | GCSへの直接パブリックアクセスを禁止 |
| `uniform_bucket_level_access` | `true` | オブジェクトレベルACLを無効化（均一管理） |
| `versioning.enabled` | `true` | 誤削除・誤上書きからの復旧 |

### D. コミット時セキュリティ（pre-commit）

**ファイル**: `.pre-commit-config.yaml`

| フック | 対象 | 検出内容 |
|--------|------|---------|
| `detect-private-key` | 全ファイル | GCP認証鍵（JSON）等の秘密鍵 |
| `checkov` | `infra/` | IaCセキュリティポリシー違反 |
| `ruff` | `app/` | Pythonコードの静的解析 |

---

## 3. インシデント対応手順

**原則**: GCPコンソールを操作してはならない。すべての対応は `infra/security.tf` の編集 → `make deploy-infra` で完結させる。

### 3.1 特定IPをブロックする

`infra/security.tf` に以下のルールを priority 1000 より前（小さい番号）に追加:

```hcl
rule {
  action   = "deny(403)"
  priority = 100
  match {
    versioned_expr = "SRC_IPS_V1"
    config { src_ip_ranges = ["1.2.3.4/32"] }
  }
  description = "Block attacker IP 1.2.3.4 - incident 2026-XX-XX"
}
```

```bash
make deploy-infra
```

### 3.2 レートリミットを強化する（スパイク時）

`infra/security.tf` の `rate_limit_threshold` ブロックの `count` を変更:

```hcl
rate_limit_threshold {
  count        = 30  # reduced from 100 during incident
  interval_sec = 60
}
```

```bash
make deploy-infra
```

---

## 4. セキュリティチェックリスト

### コミット前
- [ ] `make lint` でgitleaks/detect-private-keyが通過
- [ ] `checkov` でIaCポリシー違反がないこと
- [ ] ハードコードされたプロジェクトID・バケット名・URLがないこと

### デプロイ前
- [ ] `terraform plan` で意図しないリソース削除がないこと
- [ ] Cloud Armorルールの優先度が正しいこと
- [ ] Cloud RunのIngress設定が `INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER` であること

---

## 5. checkov スキップ一覧

| ID | 理由 |
|----|------|
| CKV_GCP_62 | アクセスログ専用バケット不要（Cloud Run requestログで代替） |

---

## Change Log

- 2026-04-07: 初版作成（`infra/security.tf`, `infra/compute.tf`, `infra/storage.tf` から逆引き）
