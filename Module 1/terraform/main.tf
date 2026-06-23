# Here we define the provider configuration
terraform {
  required_providers {
    yandex = {
      source = "yandex-cloud/yandex"
    }
  }
  required_version = ">= 0.13"
}

provider "yandex" {
  service_account_key_file = var.service_account_key_file
  cloud_id                 = var.cloud_id
  folder_id                = var.folder_id
  zone                     = var.zone
}

# Here we define resource configuration
resource "yandex_storage_bucket" "ny-taxi-bucket" {
  bucket                = var.ycs_bucket_name
  force_destroy         = true
  default_storage_class = var.ycs_storage_class

  lifecycle_rule {
    id      = "abort-incomplete-multipart-upload"
    enabled = true

    abort_incomplete_multipart_upload_days = 1
  }
}
