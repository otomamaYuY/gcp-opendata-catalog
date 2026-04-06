output "load_balancer_ip" {
  value       = google_compute_global_address.lb_ip.address
  description = "Static external IP of the Global Load Balancer. Point your DNS A record here."
}

output "cloud_run_url" {
  value       = google_cloud_run_v2_service.app.uri
  description = "Direct Cloud Run URL (access blocked by ingress policy — use LB IP instead)."
}

output "app_url" {
  value       = var.domain != "" ? "https://${var.domain}" : "http://${google_compute_global_address.lb_ip.address}"
  description = "Public-facing URL of the Open Data Catalog."
}
