# --- Network (Static IP + Load Balancer + CDN) ---

# Static global IP — reserve once, reuse across deploys.
# Point your DNS A record to this address.
resource "google_compute_global_address" "lb_ip" {
  name = "opendata-lb-ip"
}

# Serverless NEG: connects the Load Balancer to Cloud Run
resource "google_compute_region_network_endpoint_group" "cloudrun_neg" {
  name                  = "opendata-cloudrun-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.region

  cloud_run {
    service = google_cloud_run_v2_service.app.name
  }
}

# Backend Service: attaches CDN and Cloud Armor to the NEG
resource "google_compute_backend_service" "app_backend" {
  name = "opendata-backend-service"

  protocol    = "HTTP"
  port_name   = "http"
  timeout_sec = 30

  backend {
    group = google_compute_region_network_endpoint_group.cloudrun_neg.id
  }

  enable_cdn = true
  cdn_policy {
    cache_mode                   = "CACHE_ALL_STATIC"
    default_ttl                  = 3600
    max_ttl                      = 86400
    signed_url_cache_max_age_sec = 0
  }

  security_policy = google_compute_security_policy.opendata_armor_policy.id

  log_config {
    enable      = true
    sample_rate = 1.0
  }
}

# URL Map: routes all requests to the backend service
resource "google_compute_url_map" "app_url_map" {
  name            = "opendata-url-map"
  default_service = google_compute_backend_service.app_backend.id
}

# --- HTTP (port 80) ---
# With domain: redirect to HTTPS. Without domain: serve directly (dev/test).
resource "google_compute_url_map" "http_redirect" {
  count = var.domain != "" ? 1 : 0
  name  = "opendata-http-redirect"

  default_url_redirect {
    https_redirect         = true
    redirect_response_code = "MOVED_PERMANENTLY_DEFAULT"
    strip_query            = false
  }
}

resource "google_compute_target_http_proxy" "app_http_proxy" {
  name    = "opendata-http-proxy"
  url_map = var.domain != "" ? google_compute_url_map.http_redirect[0].id : google_compute_url_map.app_url_map.id
}

resource "google_compute_global_forwarding_rule" "http_forwarding_rule" {
  name        = "opendata-http-forwarding-rule"
  target      = google_compute_target_http_proxy.app_http_proxy.id
  ip_address  = google_compute_global_address.lb_ip.address
  port_range  = "80"
  ip_protocol = "TCP"
}

# --- HTTPS (port 443) — enabled only when var.domain is set ---
resource "google_compute_managed_ssl_certificate" "app_cert" {
  count = var.domain != "" ? 1 : 0
  name  = "opendata-ssl-cert"

  managed {
    domains = [var.domain]
  }
}

resource "google_compute_target_https_proxy" "app_https_proxy" {
  count            = var.domain != "" ? 1 : 0
  name             = "opendata-https-proxy"
  url_map          = google_compute_url_map.app_url_map.id
  ssl_certificates = [google_compute_managed_ssl_certificate.app_cert[0].id]
}

resource "google_compute_global_forwarding_rule" "https_forwarding_rule" {
  count       = var.domain != "" ? 1 : 0
  name        = "opendata-https-forwarding-rule"
  target      = google_compute_target_https_proxy.app_https_proxy[0].id
  ip_address  = google_compute_global_address.lb_ip.address
  port_range  = "443"
  ip_protocol = "TCP"
}
