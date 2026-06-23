variable "service_account_key_file" {
  description = "Path to the authorised key of my Yandex Service Account"
  type        = string
  sensitive   = true
}

variable "cloud_id" {
  description = "ID of the cloud where catalogue will be created"
  type        = string
}

variable "folder_id" {
  description = "ID of the catalogue where resources will be created"
  type        = string
}

variable "zone" {
  description = "Data centre location"
  default     = "ru-central1-a"
}


variable "dataset_name" {
  description = "Name of the loaded to the Cloud dataset"
  default     = "ny-taxi-dataset"
}

variable "ycs_bucket_name" {
  description = "Storage bucket name"
  default     = "ny-taxi-bucket"
}

variable "ycs_storage_class" {
  description = "Bucket storage class"
  default     = "STANDARD"
}
