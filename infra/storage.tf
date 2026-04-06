# --- Storage (Data Bucket) ---
resource "google_storage_bucket" "csv_bucket" {
  name          = "${var.project_id}-opendata-csv-storage"
  location      = var.region
  force_destroy = true # Good for dev. Set to false in production.

  uniform_bucket_level_access = true

  # All access goes through Cloud Run — block direct public access to GCS (CKV_GCP_114)
  public_access_prevention = "enforced"

  # Protect against accidental overwrites of published datasets (CKV_GCP_78)
  versioning {
    enabled = true
  }

  # checkov:skip=CKV_GCP_62: Access logging requires a dedicated log bucket.
  # For this OSS template, Cloud Run request logs provide sufficient audit trail.
}
