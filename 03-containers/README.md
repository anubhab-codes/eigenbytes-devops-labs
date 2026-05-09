# 03-containers

Lab files for the Containers section of the EigenBytes DevOps Portal.

## flask-app/

A minimal Flask application used in the [Docker lab](https://eigenbytes.com/engineering/devops/03-containers/01-docker).

```bash
cd flask-app

# Build the image
docker build -t flask-demo .

# Run it
docker run -p 5000:5000 flask-demo

# Test
curl http://localhost:5000
curl http://localhost:5000/health

# Observe layer caching — change app.py and rebuild
# The requirements layer is cached; only the COPY app.py layer re-runs
docker build -t flask-demo .
```

## production/

Two Dockerfiles for the [Production Containers lab](https://eigenbytes.com/engineering/devops/03-containers/02-production-containers).

```bash
cd production

# Build and compare sizes
docker build -f Dockerfile.insecure -t flask-insecure .
docker build -f Dockerfile.hardened -t flask-hardened .

docker images | grep flask
# flask-hardened is significantly smaller

# Verify non-root user in hardened image
docker run --rm flask-hardened whoami
# appuser

# Verify root user in insecure image
docker run --rm flask-insecure whoami
# root
```
