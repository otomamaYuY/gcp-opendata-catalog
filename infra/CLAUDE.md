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

## Checkov (IaC Security)
`checkov` runs automatically on `git commit` and in CI.
- Failures block the commit — fix the root cause, do not skip checks.
- Intentional skips must use inline `# checkov:skip=CKV_ID: reason` comments.
