# 05-platform-engineering

Lab files for the [Platform Engineering section](https://eigenbytes.com/engineering/devops/05-platform-engineering) of the EigenBytes DevOps Portal.

## .github/workflows/

These workflows fire on **your fork** automatically.

Fork the repo, push a change to `03-containers/flask-app/`, and watch the CI pipeline run:

1. Go to your fork on GitHub
2. Navigate to **Actions**
3. Push a change to `03-containers/flask-app/app.py`
4. Watch the `CI` workflow trigger: `Test → Build image`

`matrix.yml` can be triggered manually: **Actions → Matrix Build → Run workflow**

## helm/my-app/

A complete Helm chart for practice.

```bash
# Install with default values (1 replica, nginx:alpine)
helm install my-release helm/my-app/

# Verify
kubectl get all -l app=my-release
helm list

# Upgrade to production values (3 replicas)
helm upgrade my-release helm/my-app/ -f helm/my-app/values-prod.yaml
helm history my-release

# Rollback
helm rollback my-release 1

# Cleanup
helm uninstall my-release
```

## terraform/docker-demo/

No cloud account needed — uses the Docker provider.

```bash
cd terraform/docker-demo

terraform init
terraform plan
terraform apply    # type 'yes'

# Visit http://localhost:8080 — nginx is running

# Change the port and see Terraform plan a replacement
# Edit variables.tf: default = 8081
terraform plan     # shows: docker_container.web will be replaced
terraform apply

# Override without editing files
terraform apply -var="host_port=9090"

# See current state
terraform show
terraform output

# Destroy everything
terraform destroy
```
