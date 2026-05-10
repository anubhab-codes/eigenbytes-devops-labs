# EigenBytes DevOps Labs

Hands-on lab files for the [EigenBytes DevOps Portal](https://eigenbytes.com/engineering/devops).

Each folder is a self-contained lab with step-by-step instructions. Follow them in order — each one builds on the previous.

---

## Start here

**If you have not set up your environment yet, do this first:**

→ **[00-setup/](00-setup/) — Install Docker Desktop, WSL2, Kubernetes, Helm, Terraform**

Everything in the labs depends on this. It takes about 15 minutes to complete.

---

## Lab sequence

Follow the folders in order:

| Step | Folder | What you learn |
|---|---|---|
| 0 | [00-setup/](00-setup/) | Install and verify all tools |
| 1 | [03-containers/](03-containers/) | Build and run containers, layer caching, production patterns |
| 2 | [04-kubernetes/](04-kubernetes/) | StatefulSets, Ingress, ConfigMaps, Secrets, Storage, Reliability |
| 3 | [05-platform-engineering/](05-platform-engineering/) | GitHub Actions CI/CD, Helm, Terraform |
| 4 | [06-end-to-end/](06-end-to-end/) | Wire everything together: code → container → Kubernetes → Helm |

---

## What each lab covers

### [03-containers/](03-containers/)

You start with a plain Flask app and containerize it step by step.

- Lab 1: Run your first container with `docker run`
- Lab 2: Write a Dockerfile and build an image
- Lab 3: Run and test the container, understand port mapping
- Lab 4: Observe layer caching — why Dockerfile order matters
- Lab 5: Inject environment variables at runtime
- Lab 6: Get a shell inside a running container
- Lab 7: Compare insecure vs production-grade Dockerfiles (size, user, multi-stage)
- Lab 8: Clean up

### [04-kubernetes/](04-kubernetes/)

You take the containers you built and deploy them to a local Kubernetes cluster.

- **Workloads:** StatefulSet ordered startup, CronJob scheduling
- **Networking:** Ingress path-based routing
- **Configuration:** ConfigMap (env vars + mounted files), Secret, live config updates
- **Storage:** emptyDir shared between containers, PVC persistence across pod deletion
- **Reliability:** OOMKill demo, liveness and readiness probes

### [05-platform-engineering/](05-platform-engineering/)

You automate the build, packaging, and deployment pipeline.

- **GitHub Actions:** CI pipeline (test + build) that fires on your fork automatically
- **Helm:** Deploy, upgrade, rollback, and uninstall a Kubernetes app as a package
- **Terraform:** Define and manage Docker infrastructure as code

### [06-end-to-end/](06-end-to-end/)

You wire everything together in one complete workflow:

```
Python app → Docker image → Kubernetes manifests → Helm chart → upgrade → rollback
```

---

## How to use this repo

1. **Fork it.** The GitHub Actions CI pipeline only runs on your own fork.
2. **Clone your fork:**
   ```bash
   git clone https://github.com/<your-username>/eigenbytes-devops-labs
   cd eigenbytes-devops-labs
   ```
3. **Open the README for each lab** and follow the steps. Every command is explained.

The [EigenBytes DevOps Portal](https://eigenbytes.com/engineering/devops) has the conceptual background for each topic. The lab files here are the working code you run alongside it.

---

## License

MIT — fork, modify, and use freely.
