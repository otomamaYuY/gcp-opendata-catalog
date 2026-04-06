variable "project_id" {
  type        = string
  description = "GCP Project ID. Set this before running terraform apply."
  # default = "your-gcp-project-id"
}

variable "region" {
  type    = string
  default = "asia-northeast1"
}

variable "app_image" {
  type        = string
  description = "Container image for the Python app deployed to Cloud Run."
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "domain" {
  type        = string
  description = "Custom domain for HTTPS (e.g. opendata.example.com). Leave empty to use HTTP only."
  default     = ""
}

provider "google" {
  project = var.project_id
  region  = var.region
}
