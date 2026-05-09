output "container_name" {
  description = "Name of the running container"
  value       = docker_container.web.name
}

output "container_url" {
  description = "URL to access the container"
  value       = "http://localhost:${var.host_port}"
}
