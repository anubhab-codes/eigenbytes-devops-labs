# End-to-End Lab

This lab connects everything: write an app, containerize it, deploy to Kubernetes with raw manifests, then replace the manifests with a Helm chart.

**Prerequisites:** Docker Desktop with Kubernetes enabled, Helm, ingress-nginx controller.

---

## What you will build

A Flask app that returns:
- which pod handled the request (shows load balancing)
- a visit counter (resets on restart — shows stateless behaviour)
- the environment and version from env vars (shows config injection)

---

## Step 1 — Build the container image

```bash
cd 06-end-to-end/app

docker build -t lab-app:1.0.0 .
docker run -p 5000:5000 lab-app:1.0.0

curl http://localhost:5000
# {"env":"development","hostname":"...","message":"Hello from EigenBytes DevOps Labs","version":"1.0.0","visits":1}

docker stop $(docker ps -q)
```

---

## Step 2 — Deploy to Kubernetes with raw manifests

```bash
cd 06-end-to-end

kubectl apply -f k8s/

# Watch pods come up
kubectl get pods -w

# Test via port-forward
kubectl port-forward svc/lab-app-svc 8080:80 &
curl http://localhost:8080
curl http://localhost:8080   # visit counter increments

# Curl multiple times — hostname changes (different pods)
for i in $(seq 1 6); do curl -s http://localhost:8080 | python3 -m json.tool | grep hostname; done
```

---

## Step 3 — Add Ingress routing

```bash
# Install ingress-nginx if not already installed
helm upgrade --install ingress-nginx ingress-nginx \
  --repo https://kubernetes.github.io/ingress-nginx \
  --namespace ingress-nginx --create-namespace

kubectl apply -f k8s/ingress.yaml

# Add to /etc/hosts (macOS/Linux) or C:\Windows\System32\drivers\etc\hosts (Windows):
# 127.0.0.1 lab.local

curl http://lab.local
```

---

## Step 4 — Replace manifests with Helm

```bash
# Remove raw manifests
kubectl delete -f k8s/

# Deploy via Helm
helm install lab-app-release helm/

helm list
kubectl get all -l app=lab-app-release

# Test
kubectl port-forward svc/lab-app-release-svc 8080:80 &
curl http://localhost:8080
```

---

## Step 5 — Upgrade via Helm

Change the replica count and version:

```bash
helm upgrade lab-app-release helm/ \
  --set replicaCount=3 \
  --set env.APP_VERSION=1.1.0

kubectl get pods   # now 3 pods

# The hostname will cycle across all 3
for i in $(seq 1 9); do curl -s http://localhost:8080 | python3 -m json.tool | grep hostname; done
```

---

## Step 6 — Rollback

```bash
helm history lab-app-release

helm rollback lab-app-release 1
kubectl get pods   # back to 2 pods
```

---

## Cleanup

```bash
helm uninstall lab-app-release
kubectl delete -f k8s/ --ignore-not-found
pkill -f "port-forward"
docker rmi lab-app:1.0.0
```

---

## What just happened

You went from a Python file to a production-grade Kubernetes deployment:

1. **Docker** packaged the app as an immutable image
2. **Kubernetes manifests** declared the desired state (2 pods, a service, ingress)
3. **Kubernetes** reconciled actual state to desired state
4. **Helm** replaced the static manifests with a templated, versioned chart
5. **Helm upgrade/rollback** gave you controlled deployment and instant recovery
