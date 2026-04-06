# --- Security & WAF (Threat Response via IaC) ---
# Edit this file to respond to attacks: add IP blocks, tighten rate limits, etc.
# After editing, run: make deploy-infra
resource "google_compute_security_policy" "opendata_armor_policy" {
  name        = "opendata-security-policy"
  description = "Basic threat protection and rate limiting for Open Data catalog app."

  # Rule 1: Rate limiting — max 100 requests per minute per IP
  rule {
    action   = "throttle"
    priority = 1000
    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }
    description = "Rate limit: 100 req/min per IP to prevent abuse"
    rate_limit_options {
      conform_action = "allow"
      exceed_action  = "deny(429)"
      rate_limit_threshold {
        count        = 100
        interval_sec = 60
      }
    }
  }

  # Rule 2: Block Log4j2 exploitation attempts (CVE-2021-44228 / Log4Shell) (CKV_GCP_73)
  rule {
    action   = "deny(403)"
    priority = 1500
    match {
      expr {
        expression = "evaluatePreconfiguredExpr('cve-canary')"
      }
    }
    description = "Block Log4j2 (Log4Shell) exploitation attempts - CVE-2021-44228"
  }

  # Rule 3: Block known malicious scanner user-agents
  rule {
    action   = "deny(403)"
    priority = 2000
    match {
      expr {
        expression = "request.headers['user-agent'].matches('(?i)(nikto|sqlmap|nmap|masscan|zgrab)')"
      }
    }
    description = "Block known vulnerability scanners and attack tools"
  }

  # Default rule (required): Allow all other traffic
  rule {
    action   = "allow"
    priority = 2147483647
    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }
    description = "Default: allow legitimate traffic"
  }
}
