variable "nginx_tag" {
  description = "nginx image tag"
  type        = string
  default     = "alpine"
}

variable "host_port" {
  description = "Host port to expose the container on"
  type        = number
  default     = 8080
}
