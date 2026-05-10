# Kubernetes

**Prerequisite:** Complete [00-setup](../00-setup/) and [03-containers](../03-containers/) first.

---

## What you will learn

- How Kubernetes manages containers — why you don't run them directly with `docker run`
- StatefulSets: ordered startup, stable names, and why that matters
- CronJobs: scheduled tasks inside the cluster
- Ingress: how HTTP traffic gets routed to the right service
- ConfigMaps and Secrets: how to inject config without rebuilding images
- Storage: the difference between ephemeral and persistent data
- Reliability: resource limits, OOMKill, and health probes

---

## Before you start

Verify your cluster is healthy:

```bash
kubectl cluster-info
```

Expected output:

```
Kubernetes control plane is running at https://127.0.0.1:6443
```

```bash
kubectl get nodes
```

Expected output:

```
NAME             STATUS   ROLES           AGE   VERSION
docker-desktop   Ready    control-plane   10m   v1.29.x
```

If you see `NotReady`, Kubernetes is still starting. Wait a minute and try again.

---

## The mental model

Before running any commands, understand what Kubernetes is doing.

You write a YAML file that describes **what you want** — "I want 3 copies of this container running". You hand it to Kubernetes with `kubectl apply`. Kubernetes figures out how to make reality match what you described, and keeps checking forever.

If a container crashes, Kubernetes restarts it. If a node dies, Kubernetes reschedules the containers on another node. You describe the desired state. Kubernetes enforces it.

Every resource in Kubernetes has:
- A **kind** (Deployment, Pod, Service, etc.)
- A **name**
- A **spec** describing what you want

---

## Workloads

### Lab W1 — StatefulSet: ordered startup with stable names

A **Deployment** manages stateless apps — pods are interchangeable. A **StatefulSet** manages stateful apps — each pod has a stable identity and its own storage.

The key differences:
- StatefulSet pods are named `web-0`, `web-1`, `web-2` — always the same names
- They start in order: `web-0` starts first, then `web-1`, then `web-2`
- They stop in reverse order: `web-2` stops first
- Each gets its own PersistentVolumeClaim — their storage is separate

This matters for databases (each replica has its own data) and message queues (ordered startup prevents split-brain).

**Apply the StatefulSet:**

```bash
kubectl apply -f workloads/statefulset.yaml
```

Expected output:

```
statefulset.apps/web created
service/web created
```

**Watch pods start up in order:**

```bash
kubectl get pods -w
```

You will see them come up one at a time:

```
NAME    READY   STATUS              RESTARTS
web-0   0/1     ContainerCreating   0
web-0   1/1     Running             0
web-1   0/1     ContainerCreating   0
web-1   1/1     Running             0
web-2   0/1     ContainerCreating   0
web-2   1/1     Running             0
```

`web-1` does not start until `web-0` is `Running`. That is ordered startup.

Press `Ctrl+C` to stop watching.

**Verify the stable names:**

```bash
kubectl get pods
```

```
NAME    READY   STATUS    RESTARTS
web-0   1/1     Running   0
web-1   1/1     Running   0
web-2   1/1     Running   0
```

**Delete one pod and watch it come back with the same name:**

```bash
kubectl delete pod web-1
kubectl get pods -w
```

```
NAME    READY   STATUS        RESTARTS
web-0   1/1     Running       0
web-1   1/1     Terminating   0
web-2   1/1     Running       0
web-1   0/1     Pending       0
web-1   0/1     ContainerCreating   0
web-1   1/1     Running       0
```

It came back as `web-1`, not `web-3`. A Deployment would create a new pod with a random name. A StatefulSet preserves identity.

**Cleanup:**

```bash
kubectl delete -f workloads/statefulset.yaml
```

---

### Lab W2 — CronJob: scheduled tasks

A **CronJob** runs a container on a schedule, just like `cron` on Linux. The schedule uses the same syntax: `*/5 * * * *` = every 5 minutes.

```bash
kubectl apply -f workloads/cronjob.yaml
```

**Check the CronJob:**

```bash
kubectl get cronjobs
```

Expected output:

```
NAME          SCHEDULE      SUSPEND   ACTIVE   LAST SCHEDULE   AGE
cleanup-job   */5 * * * *   False     0        <none>          30s
```

A CronJob does not run immediately. It waits for the next scheduled time. Since this one runs every 5 minutes, wait up to 5 minutes.

**Trigger it manually without waiting:**

```bash
kubectl create job manual-run --from=cronjob/cleanup-job
```

**Watch the job run:**

```bash
kubectl get jobs
```

```
NAME          COMPLETIONS   DURATION   AGE
manual-run    1/1           8s         15s
```

`1/1` means 1 pod ran and completed successfully.

**See what it printed:**

```bash
kubectl logs job/manual-run
```

Expected output:

```
Running cleanup at Mon Jan 6 12:00:00 UTC 2025
Simulating work...
Done.
```

**Cleanup:**

```bash
kubectl delete job manual-run
kubectl delete -f workloads/cronjob.yaml
```

---

## Networking

### Lab N1 — Ingress: routing HTTP traffic by path

Without Ingress, every service that needs external access requires its own load balancer. With Ingress, one load balancer handles all your services using path-based routing.

```
Internet → Ingress (one load balancer)
              ├── /api  → api-service
              └── /     → frontend-service
```

The `ingress.yaml` in this repo defines those rules. But rules alone do nothing — you need the NGINX Ingress Controller installed first (done in [00-setup](../00-setup/)).

**Verify the controller is running:**

```bash
kubectl get pods -n ingress-nginx
```

Expected output:

```
NAME                                        READY   STATUS
ingress-nginx-controller-xxxxxxxxx-xxxxx    1/1     Running
```

If it is not running, go back to [00-setup](../00-setup/) Step 6.

**Apply the Ingress rules:**

```bash
kubectl apply -f networking/ingress.yaml
```

**Check the Ingress:**

```bash
kubectl get ingress
```

Expected output:

```
NAME          CLASS   HOSTS       ADDRESS     PORTS   AGE
app-ingress   nginx   app.local   localhost   80      30s
```

The `ADDRESS` shows `localhost` — traffic coming in to `http://app.local` on your machine will be routed according to the rules.

> In a real environment, the ADDRESS would be a cloud load balancer's public IP. Locally, it maps to 127.0.0.1.

**Look at the rules in detail:**

```bash
kubectl describe ingress app-ingress
```

Look for the `Rules` section:

```
Rules:
  Host        Path  Backends
  ----        ----  --------
  app.local
              /api    api-service:80
              /       frontend-service:80
```

This Ingress routes traffic to services named `api-service` and `frontend-service`. Those services do not exist in your cluster yet (this is just the routing config). The end-to-end lab in [06-end-to-end](../06-end-to-end/) shows the full picture.

**Cleanup:**

```bash
kubectl delete -f networking/
```

---

## Configuration

### Lab C1 — ConfigMap: inject config without rebuilding images

A ConfigMap stores non-sensitive configuration as key-value pairs. The pod reads it as environment variables or as files mounted into the container.

Without ConfigMaps: config is baked into the image → different image for dev, staging, prod.
With ConfigMaps: config is separate → same image everywhere, different ConfigMap per environment.

**Apply:**

```bash
kubectl apply -f configuration/configmap-demo.yaml
```

This creates:
1. A ConfigMap with `APP_ENV`, `LOG_LEVEL`, `DATABASE_HOST`, and a `config.json` file
2. A Pod that reads the ConfigMap as both environment variables and a mounted file

**Check the pod started:**

```bash
kubectl get pod configmap-demo
```

Wait until `STATUS` is `Running` (takes 10–20 seconds).

**Read the logs:**

```bash
kubectl logs configmap-demo
```

Expected output:

```
APP_ENV=staging
LOG_LEVEL=info
{
  "environment": "staging",
  "logLevel": "info",
  "featureFlags": {
    "newDashboard": true
  }
}
```

The pod printed:
- The env vars it received from the ConfigMap
- The contents of `/config/config.json` — the file that was mounted from the ConfigMap

**Verify by getting a shell in the pod:**

```bash
kubectl exec -it configmap-demo -- sh
```

Inside the pod:

```bash
echo $APP_ENV           # staging
echo $LOG_LEVEL         # info
cat /config/config.json # the mounted file
env | grep -E "APP|LOG" # all env vars from the ConfigMap
exit
```

**Cleanup:**

```bash
kubectl delete -f configuration/configmap-demo.yaml
```

---

### Lab C2 — Secret: inject sensitive config securely

Secrets work the same way as ConfigMaps, but they are for sensitive values like passwords and API keys. Kubernetes stores them base64-encoded (not encrypted by default, but access-controlled separately from ConfigMaps).

```bash
kubectl apply -f configuration/secret-demo.yaml
```

**Wait for the pod to run:**

```bash
kubectl get pod secret-demo
```

**Read the logs:**

```bash
kubectl logs secret-demo
```

Expected output:

```
DB_PASS=supersecret123
apikey  # the secret file name
```

**Check that the raw Secret value is not visible with kubectl get:**

```bash
kubectl get secret app-secret -o yaml
```

You will see:

```yaml
data:
  API_KEY: c2stYWJjMTIzZGVmNDU2
  DATABASE_PASSWORD: c3VwZXJzZWNyZXQxMjM=
```

Those values are base64-encoded, not plain text. Anyone with `kubectl get secret` access can decode them — Secrets alone are not enough for production security. But they are a step above storing passwords in ConfigMaps or in your container image.

**Decode a value to verify:**

```bash
kubectl get secret app-secret -o jsonpath='{.data.DATABASE_PASSWORD}' | base64 --decode
```

Expected output:

```
supersecret123
```

**Cleanup:**

```bash
kubectl delete -f configuration/secret-demo.yaml
```

---

### Lab C3 — Live config update via volume mount

When a ConfigMap is mounted as a volume (not as env vars), Kubernetes automatically updates the file inside running pods when the ConfigMap changes. No pod restart needed.

```bash
kubectl apply -f configuration/vol-demo.yaml
```

**Follow the pod's logs:**

```bash
kubectl logs vol-demo -f
```

You will see it printing the config file contents every 15 seconds:

```
mode=normal
max_connections=10
mode=normal
max_connections=10
```

**In a second terminal, edit the ConfigMap:**

```bash
kubectl edit configmap live-config
```

This opens the ConfigMap in your editor. Find the `app.properties` section and change the values:

```yaml
data:
  app.properties: |
    mode=maintenance
    max_connections=0
```

Save and exit the editor.

**Watch the first terminal.** Within 60 seconds, the log output will change:

```
mode=maintenance
max_connections=0
```

The file inside the pod updated automatically. The pod never restarted.

> This only works for volume-mounted ConfigMaps. Environment variables from ConfigMaps do NOT update live — they are set at pod start time. To update env vars from a ConfigMap change, you must restart the pods.

**Cleanup:**

```bash
kubectl delete -f configuration/vol-demo.yaml
```

---

## Storage

### Lab S1 — emptyDir: shared storage between containers in a pod

An `emptyDir` volume is created when a pod starts and deleted when the pod stops. It is temporary — but it can be shared between multiple containers in the same pod.

The demo has two containers in one pod:
- `writer` — writes the current timestamp to `/shared/timestamp.txt` every 5 seconds
- `reader` — reads and prints that file every 5 seconds

Both containers mount the same `emptyDir` volume. Neither container can see the other's processes, but they share the filesystem at `/shared`.

```bash
kubectl apply -f storage/emptydir-demo.yaml
```

**Check logs from the writer:**

```bash
kubectl logs emptydir-demo -c writer
```

Expected output:

```
Mon Jan  6 12:00:00 UTC 2025
Mon Jan  6 12:00:05 UTC 2025
Mon Jan  6 12:00:10 UTC 2025
```

**Check logs from the reader:**

```bash
kubectl logs emptydir-demo -c reader
```

Expected output:

```
reader sees:
Mon Jan  6 12:00:00 UTC 2025
reader sees:
Mon Jan  6 12:00:05 UTC 2025
```

The reader is reading what the writer wrote — through the shared volume.

**Delete the pod and prove the data is gone:**

```bash
kubectl delete pod emptydir-demo
```

Kubernetes re-creates it (it's a standalone pod, so actually it won't — you would need to re-apply). The emptyDir volume is created fresh. The old data is gone.

**Cleanup:**

```bash
kubectl delete -f storage/emptydir-demo.yaml
```

---

### Lab S2 — PersistentVolumeClaim: data that survives pod deletion

A PersistentVolumeClaim (PVC) requests a piece of storage from the cluster. Unlike emptyDir, this storage exists independently of any pod. Pods can attach to it, write data, get deleted, and a new pod can attach to the same PVC and find the data still there.

This is how you run databases in Kubernetes.

**Step 1: Apply the PVC and the writer pod:**

```bash
kubectl apply -f storage/pvc-demo.yaml
```

This creates:
- A `PersistentVolumeClaim` requesting 500Mi of storage
- A pod named `pvc-writer` that mounts it and writes a file

**Wait for the writer to complete:**

```bash
kubectl get pod pvc-writer
```

Wait until STATUS shows `Running`.

**Check what the writer logged:**

```bash
kubectl logs pvc-writer
```

Expected output:

```
wrote file
```

The writer wrote a file at `/data/evidence.txt` on the PVC.

**Step 2: Delete the writer pod:**

```bash
kubectl delete pod pvc-writer
```

The pod is gone. But the PVC still exists:

```bash
kubectl get pvc
```

Expected output:

```
NAME       STATUS   VOLUME                                     CAPACITY   ACCESS MODES
data-pvc   Bound    pvc-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx   500Mi      RWO
```

`STATUS: Bound` means storage is allocated and waiting. The data written by `pvc-writer` is still there.

**Step 3: Apply the reader pod:**

```bash
kubectl apply -f storage/pvc-reader.yaml
```

**Check what the reader finds:**

```bash
kubectl logs pvc-reader
```

Expected output:

```
reading persistent data:
written at Mon Jan  6 12:00:00 UTC 2025
```

The reader found the file that the writer left behind — even though the writer pod no longer exists. This is persistent storage.

**Cleanup:**

```bash
kubectl delete -f storage/
kubectl delete pvc data-pvc
```

---

## Reliability

### Lab R1 — Resource limits and OOMKill

If you don't set resource limits, a single misbehaving pod can consume all memory on a node and starve every other pod on it.

Resource limits tell Kubernetes: "this pod is not allowed to use more than X memory and Y CPU". If a pod tries to exceed its memory limit, Kubernetes kills it with `OOMKilled` (Out of Memory Killed) and optionally restarts it.

The `limits-demo` pod intentionally tries to allocate 150MB of memory, but its limit is 100MB.

```bash
kubectl apply -f reliability/limits-demo.yaml
```

**Watch what happens:**

```bash
kubectl get pod limits-demo -w
```

You will see the pod start, then be killed:

```
NAME          READY   STATUS              RESTARTS
limits-demo   0/1     ContainerCreating   0
limits-demo   1/1     Running             0
limits-demo   0/1     OOMKilled           0
limits-demo   0/1     CrashLoopBackOff    1
```

`OOMKilled` = the pod tried to use more memory than its limit allowed. Kubernetes killed it.
`CrashLoopBackOff` = Kubernetes is trying to restart it, but backing off between attempts.

**Press Ctrl+C and get more detail:**

```bash
kubectl describe pod limits-demo
```

Scroll to the `Containers` section and look for `Last State`:

```
Last State:
  Terminated:
    Reason: OOMKilled
    Exit Code: 137
    ...
Limits:
  cpu:     200m
  memory:  100Mi
Requests:
  cpu:     100m
  memory:  50Mi
```

Exit code 137 = killed by signal (OOMKill is signal 9).

**Cleanup:**

```bash
kubectl delete -f reliability/limits-demo.yaml
```

---

### Lab R2 — Liveness and readiness probes

Kubernetes does not automatically know if your app is healthy — it only knows if the container process is running. A container can be running but completely broken (deadlock, memory leak, cannot connect to database).

Probes tell Kubernetes how to check.

- **Liveness probe** — "Is the container still alive? If not, restart it."
- **Readiness probe** — "Is the container ready to receive traffic? If not, remove it from load balancing."

The `liveness-demo.yaml` deploys nginx with both probes checking the `/` path on port 80.

```bash
kubectl apply -f reliability/liveness-demo.yaml
```

**Wait for the pod to be running:**

```bash
kubectl get pods -l app=liveness-demo
```

```
NAME                            READY   STATUS    RESTARTS
liveness-demo-xxxxxxxxx-xxxxx   1/1     Running   0
```

**See the probe configuration:**

```bash
kubectl describe pod -l app=liveness-demo
```

Scroll to the `Containers` section and find:

```
Liveness:   http-get http://:80/ delay=5s timeout=1s period=10s failure=3
Readiness:  http-get http://:80/ delay=3s timeout=1s period=5s  failure=2
```

What these settings mean:

| Setting | Liveness value | What it means |
|---|---|---|
| `delay` | 5s | Wait 5s after start before first check |
| `period` | 10s | Check every 10 seconds |
| `failure` | 3 | Fail 3 times in a row before taking action |

For liveness: 3 consecutive failures → restart the container.
For readiness: 2 consecutive failures → stop sending traffic to it.

**Simulate a failing liveness probe:**

Get a shell in the pod and break nginx:

```bash
kubectl exec -it $(kubectl get pod -l app=liveness-demo -o name) -- sh
```

Inside the pod:

```bash
# Kill nginx — the process that the probe checks
kill 1
```

The shell will disconnect. Kubernetes detects the liveness probe failing and restarts the container.

**Watch the restart happen:**

```bash
kubectl get pods -l app=liveness-demo -w
```

```
NAME                            READY   STATUS    RESTARTS
liveness-demo-xxxxxxxxx-xxxxx   1/1     Running   0
liveness-demo-xxxxxxxxx-xxxxx   0/1     Error     0
liveness-demo-xxxxxxxxx-xxxxx   1/1     Running   1
```

`RESTARTS: 1` — Kubernetes detected the failure and restarted the container automatically.

**Cleanup:**

```bash
kubectl delete -f reliability/
```

---

## Summary

| Concept | What problem it solves |
|---|---|
| StatefulSet | Stateful apps need stable names and ordered startup |
| CronJob | Scheduled tasks inside the cluster |
| Ingress | One load balancer routes to many services by path/host |
| ConfigMap | Config separated from code — same image, different environments |
| Secret | Sensitive config with access controls separate from regular config |
| emptyDir | Share data between containers in the same pod (temporary) |
| PVC | Persistent storage that survives pod deletion |
| Resource limits | Prevent one pod from starving the rest of the cluster |
| Liveness probe | Auto-restart broken containers |
| Readiness probe | Stop routing traffic to containers that aren't ready |

**Next:** [05-platform-engineering](../05-platform-engineering/) — CI/CD, Helm, and Terraform.
