# Infra Guidelines (Terraform / GCP)

> Loaded automatically when working in `infra/`. Root rules apply too — see `../CLAUDE.md`.

## IaC-Only Rule
**Never click the GCP Console to fix threats.** Always edit Terraform → `make deploy-infra`.

## Key Files

| File | Purpose |
|------|---------|
| `security.tf` | Cloud Armor WAF rules ← **edit for threat response** |
| `networking.tf` | Global LB, CDN, HTTPS |
| `compute.tf` | Cloud Run service + IAM |
| `storage.tf` | GCS bucket |
| `main.tf` | Provider + variables |
| `outputs.tf` | Terraform outputs |

## Threat Response Playbook

### Block a specific IP
Add a rule **before** priority 1000 in `security.tf`:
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
Then: `make deploy-infra`

### Tighten rate limit (during traffic spike)
In `security.tf`, lower `count` in the `rate_limit_threshold` block:
```hcl
rate_limit_threshold {
  count        = 30  # reduced from 100
  interval_sec = 60
}
```
Then: `make deploy-infra`

## Terraform GCP Resource Quick Reference

| Terraform Resource | GCP サービス |
|--------------------|-------------|
| `google_compute_security_policy` | Cloud Armor WAF |
| `google_cloud_run_v2_service` | Cloud Run |
| `google_compute_global_forwarding_rule` | LB フロントエンド |
| `google_compute_backend_service` | LB バックエンド |
| `google_compute_url_map` | URL ルーティング |
| `google_compute_managed_ssl_certificate` | マネージド HTTPS 証明書 |
| `google_compute_global_address` | 静的外部 IP |
| `google_storage_bucket` | GCS バケット |

**よくある属性ミス**:
- Cloud Run ingress 制限: `ingress = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"` (v2 API)
- Cloud Armor rate limit: `rate_limit_threshold` は `throttle` アクション内にネスト必須
- GCS 公開防止: `public_access_prevention = "enforced"` (均一バケットレベルアクセスも必要)

## Checkov (IaC Security)
`checkov` runs automatically on `git commit` and in CI.
- Failures block the commit — fix the root cause, do not skip checks.
- Intentional skips must use inline `# checkov:skip=CKV_ID: reason` comments.
