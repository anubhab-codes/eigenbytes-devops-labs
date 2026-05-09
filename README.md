# EigenBytes DevOps Labs

Hands-on lab files for the [EigenBytes DevOps Portal](https://eigenbytes.com/engineering/devops).

Fork this repo and use the files alongside the portal — every hands-on section links here.

---

## Quick Start

```bash
git clone https://github.com/<your-username>/eigenbytes-devops-labs
cd eigenbytes-devops-labs
```

**Prerequisites (install once):**

| Tool | Used in |
|------|---------|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Containers, Kubernetes |
| [kubectl](https://kubernetes.io/docs/tasks/tools/) | Kubernetes (enable in Docker Desktop settings) |
| [Helm](https://helm.sh/docs/intro/install/) | Platform Engineering |
| [Terraform](https://developer.hashicorp.com/terraform/install) | Platform Engineering |
| [GitHub CLI (gh)](https://cli.github.com/) | Source Control |

Enable Kubernetes in Docker Desktop: **Settings → Kubernetes → Enable Kubernetes → Apply**

---

## Lab Index

| Folder | Portal Section | What you build |
|--------|---------------|----------------|
| [03-containers/flask-app/](03-containers/flask-app/) | [Docker](https://eigenbytes.com/engineering/devops/03-containers/01-docker) | Containerize a Flask app, observe layer caching |
| [03-containers/production/](03-containers/production/) | [Production Containers](https://eigenbytes.com/engineering/devops/03-containers/02-production-containers) | Compare insecure vs hardened Dockerfile |
| [04-kubernetes/workloads/](04-kubernetes/workloads/) | [Workloads](https://eigenbytes.com/engineering/devops/04-kubernetes/02-workloads) | StatefulSet ordered startup, CronJob scheduling |
| [04-kubernetes/networking/](04-kubernetes/networking/) | [Networking](https://eigenbytes.com/engineering/devops/04-kubernetes/03-networking) | Ingress path-based routing |
| [04-kubernetes/configuration/](04-kubernetes/configuration/) | [Configuration](https://eigenbytes.com/engineering/devops/04-kubernetes/04-configuration) | ConfigMap + Secret injection, live updates |
| [04-kubernetes/storage/](04-kubernetes/storage/) | [Storage](https://eigenbytes.com/engineering/devops/04-kubernetes/05-storage) | emptyDir shared volume, PVC persistence |
| [04-kubernetes/reliability/](04-kubernetes/reliability/) | [Reliability](https://eigenbytes.com/engineering/devops/04-kubernetes/06-reliability) | OOMKilled demo, liveness + readiness probes |
| [05-platform-engineering/.github/](05-platform-engineering/.github/workflows/) | [GitHub Actions](https://eigenbytes.com/engineering/devops/05-platform-engineering/02-github-actions) | CI pipeline fires on your fork automatically |
| [05-platform-engineering/helm/](05-platform-engineering/helm/) | [Helm](https://eigenbytes.com/engineering/devops/05-platform-engineering/05-helm) | Deploy, upgrade, rollback a Helm release |
| [05-platform-engineering/terraform/](05-platform-engineering/terraform/docker-demo/) | [Terraform](https://eigenbytes.com/engineering/devops/05-platform-engineering/06-terraform) | Plan/apply/destroy Docker infrastructure |
| [06-end-to-end/](06-end-to-end/) | End-to-End Lab | Full stack: app → Docker → Kubernetes → Helm |

---

## How to Use

Each folder has its own `README.md` with lab instructions. The portal pages provide the conceptual context; these files are the working code.

The `.github/workflows/` directory is active — when you fork and push, the CI pipeline runs on your fork.

---

## License

MIT — fork, modify, and use freely.
