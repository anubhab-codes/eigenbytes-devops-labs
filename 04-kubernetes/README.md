# 04-kubernetes

Lab manifests for the [Kubernetes section](https://eigenbytes.com/engineering/devops/04-kubernetes) of the EigenBytes DevOps Portal.

**Prerequisite:** Docker Desktop with Kubernetes enabled.

```bash
kubectl cluster-info   # verify cluster is running
```

## workloads/

```bash
# StatefulSet — observe ordered startup (web-0, web-1, web-2)
kubectl apply -f workloads/statefulset.yaml
kubectl get pods -w
kubectl get pods       # web-0, web-1, web-2 — stable names

# Delete a pod — it comes back with the same name
kubectl delete pod web-1
kubectl get pods -w    # web-1 restarts, not web-3

# CronJob — runs every 5 minutes
kubectl apply -f workloads/cronjob.yaml
kubectl get cronjobs
kubectl get jobs       # jobs created by the cronjob
kubectl logs job/<job-name>

# Cleanup
kubectl delete -f workloads/
```

## networking/

```bash
# Requires ingress-nginx controller:
helm upgrade --install ingress-nginx ingress-nginx \
  --repo https://kubernetes.github.io/ingress-nginx \
  --namespace ingress-nginx --create-namespace

kubectl apply -f networking/ingress.yaml
kubectl get ingress

# Cleanup
kubectl delete -f networking/
```

## configuration/

```bash
# ConfigMap — env vars + volume mount
kubectl apply -f configuration/configmap-demo.yaml
kubectl logs configmap-demo

# Secret — env var + volume mount
kubectl apply -f configuration/secret-demo.yaml
kubectl logs secret-demo

# Live update demo
kubectl apply -f configuration/vol-demo.yaml
kubectl logs vol-demo -f
# In another terminal, edit the ConfigMap:
# kubectl edit configmap live-config
# Watch the file update in the logs within ~60s

# Cleanup
kubectl delete -f configuration/
```

## storage/

```bash
# emptyDir — shared volume between containers
kubectl apply -f storage/emptydir-demo.yaml
kubectl logs emptydir-demo -c writer
kubectl logs emptydir-demo -c reader

# PVC persistence demo
kubectl apply -f storage/pvc-demo.yaml
kubectl logs pvc-writer         # "wrote file"
kubectl delete pod pvc-writer   # pod gone, PVC still exists
kubectl apply -f storage/pvc-reader.yaml
kubectl logs pvc-reader         # "written at..." — data survived

# Cleanup
kubectl delete -f storage/
kubectl delete pvc data-pvc
```

## reliability/

```bash
# OOMKilled demo
kubectl apply -f reliability/limits-demo.yaml
kubectl get pod limits-demo -w
# Status transitions to OOMKilled

kubectl describe pod limits-demo
# Last State shows OOMKilled, exit code 137

# Liveness + readiness probes
kubectl apply -f reliability/liveness-demo.yaml
kubectl describe pod -l app=liveness-demo
# Look for: Liveness and Readiness sections showing probe config

# Cleanup
kubectl delete -f reliability/
```
