# Environment Setup

Everything you need to install before running any lab in this repo. Do this once and every lab will just work.

---

## What you are installing and why

| Tool | Why you need it |
|---|---|
| **WSL2** | Runs a real Linux environment inside Windows. Docker and most DevOps tools work best on Linux. |
| **Docker Desktop** | Runs containers on your machine. Also bundles kubectl and a local Kubernetes cluster. |
| **Kubernetes (via Docker Desktop)** | A single-node Kubernetes cluster running locally. No cloud account needed. |
| **Helm** | Package manager for Kubernetes. Used in the Platform Engineering labs. |
| **Terraform** | Infrastructure as code. Used in the Platform Engineering labs. |
| **NGINX Ingress Controller** | Routes HTTP traffic into your local Kubernetes cluster. Required for Ingress labs. |

---

## Step 1 — Install WSL2

WSL2 (Windows Subsystem for Linux 2) gives you a real Ubuntu terminal inside Windows. Docker Desktop uses it as its engine.

**Open PowerShell as Administrator** (search for PowerShell → right-click → Run as administrator):

```powershell
wsl --install
```

This installs WSL2 and Ubuntu in one command. When it finishes, **restart your computer**.

After the restart, Ubuntu will open automatically and ask you to create a username and password. Pick anything simple — you will use this to run `sudo` commands.

**Verify WSL2 is working:**

```powershell
wsl --list --verbose
```

You should see something like:

```
  NAME      STATE           VERSION
* Ubuntu    Running         2
```

The `VERSION` must be `2`. If it shows `1`, run:

```powershell
wsl --set-version Ubuntu 2
```

> **Stuck?** If `wsl --install` says virtualization is not enabled, you need to enable it in your BIOS. Search for "enable virtualization Windows 11" for your specific laptop model.

---

## Step 2 — Install Docker Desktop

1. Download Docker Desktop from [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
2. Run the installer. Accept defaults.
3. When it finishes, **restart your computer** if prompted.
4. Open Docker Desktop from the Start menu.

**Configure WSL2 integration:**

Once Docker Desktop is open, click the **gear icon (Settings)** in the top right.

- **Settings → General** → make sure **"Use the WSL 2 based engine"** is checked
- **Settings → Resources → WSL Integration** → toggle on your Ubuntu distro

Click **"Apply & Restart"**.

**Verify Docker is working:**

Open your Ubuntu terminal (search "Ubuntu" in Start menu) and run:

```bash
docker version
```

You should see both a `Client` and `Server` section. If you only see the client, Docker Desktop is not running — open it from the Start menu first.

```bash
docker run hello-world
```

Expected output includes:

```
Hello from Docker!
This message shows that your installation appears to be working correctly.
```

If you see this, Docker is working.

---

## Step 3 — Enable Kubernetes

Docker Desktop includes a single-node Kubernetes cluster you can run locally. This is what you will use for all Kubernetes labs — no cloud account needed.

In Docker Desktop, click **Settings → Kubernetes**:

- Check **"Enable Kubernetes"**
- Click **"Apply & Restart"**

Docker Desktop will download Kubernetes components. **This takes 2–5 minutes** the first time. You will see a spinning icon in the bottom left. Wait until it turns into a **green dot** that says "Kubernetes running".

**Verify Kubernetes is working:**

```bash
kubectl get nodes
```

Expected output:

```
NAME             STATUS   ROLES           AGE   VERSION
docker-desktop   Ready    control-plane   2m    v1.29.x
```

One node, status `Ready`. That is your local cluster.

```bash
kubectl cluster-info
```

Expected output:

```
Kubernetes control plane is running at https://127.0.0.1:6443
CoreDNS is running at https://127.0.0.1:6443/api/v1/...
```

> **Kubernetes stuck starting?** Go to Settings → Kubernetes → "Reset Kubernetes Cluster". Wait 3 minutes and try again.

---

## Step 4 — Install Helm

Helm is the package manager for Kubernetes. It installs apps into your cluster using pre-built charts.

**Option A — winget (recommended on Windows):**

```powershell
winget install Helm.Helm
```

**Option B — manual install:**

Download the latest release from [helm.sh/docs/intro/install](https://helm.sh/docs/intro/install/) and add it to your PATH.

**Verify:**

```bash
helm version
```

Expected output:

```
version.BuildInfo{Version:"v3.x.x", ...}
```

---

## Step 5 — Install Terraform

Terraform is used to define infrastructure as code. In the labs you will use it to manage Docker containers as if they were cloud resources.

**Option A — winget:**

```powershell
winget install Hashicorp.Terraform
```

**Option B — manual install:**

Download from [developer.hashicorp.com/terraform/install](https://developer.hashicorp.com/terraform/install) and add to your PATH.

**Verify:**

```bash
terraform version
```

Expected output:

```
Terraform v1.x.x
on windows_amd64
```

---

## Step 6 — Install the NGINX Ingress Controller

Several Kubernetes labs use Ingress to route HTTP traffic. Ingress rules are just config — you also need a controller that reads those rules and acts on them. NGINX Ingress Controller is the most common one.

Run this once:

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.10.1/deploy/static/provider/cloud/deploy.yaml
```

Then wait for it to be ready:

```bash
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s
```

When you see `condition met`, the ingress controller is running.

**Verify:**

```bash
kubectl get pods -n ingress-nginx
```

Expected output:

```
NAME                                        READY   STATUS    RESTARTS
ingress-nginx-controller-xxxxxxxxx-xxxxx    1/1     Running   0
```

---

## Final verification checklist

Run all of these. Every one should return a version or show healthy output before you start the labs.

```bash
# Docker — shows client + server versions
docker version

# Docker — pulls and runs a test container
docker run --rm hello-world

# Kubernetes — shows your local node as Ready
kubectl get nodes

# Kubernetes — shows cluster API address
kubectl cluster-info

# Helm — shows version
helm version

# Terraform — shows version
terraform version

# Ingress controller — shows pod Running
kubectl get pods -n ingress-nginx
```

If all of these pass, you are ready. Move on to [03-containers](../03-containers/).

---

## Common issues

**`docker: command not found` in Ubuntu terminal**

Docker Desktop is not running. Open it from the Windows Start menu and wait for it to fully start (green icon in taskbar), then try again.

**`kubectl get nodes` shows `NotReady`**

Kubernetes is still starting. Wait 1 minute and run the command again. If it stays `NotReady` for more than 5 minutes, go to Docker Desktop → Settings → Kubernetes → Reset Kubernetes Cluster.

**`helm: command not found`**

Close your terminal and open a new one. If still not found, the install did not add Helm to PATH. Re-run the winget command or add the binary location to your PATH manually.

**`wsl --install` says WSL is already installed but Docker won't connect**

Run `wsl --update` to update to the latest WSL2 kernel, then restart Docker Desktop.

**Kubernetes pods stuck in `Pending`**

Your local cluster is out of resources. Run `kubectl get nodes` and check the resource usage. Restart Docker Desktop or increase the memory allocation in Settings → Resources.
