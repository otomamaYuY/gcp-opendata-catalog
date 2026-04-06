# --- Storage (Data Bucket) ---
resource "google_storage_bucket" "csv_bucket" {
  name          = "${var.project_id}-opendata-csv-storage"
  location      = var.region
  force_destroy = true # Good for dev. Set to false in production.

  uniform_bucket_level_access = true
}
