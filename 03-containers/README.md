# Containers

**Prerequisite:** Complete [00-setup](../00-setup/) before starting these labs.

---

## What you will learn

- What a container actually is and why it exists
- How to build a container image from a Dockerfile
- How to run, inspect, and stop containers
- How Docker layer caching works and why it matters for build speed
- How to pass configuration into a container at runtime
- How to get a shell inside a running container
- What makes a production-grade container different from a development one

---

## The idea in one paragraph

A container is a process running in isolation. It has its own filesystem, its own network interface, and cannot see other processes on your machine. You package everything your app needs — the code, the runtime, the libraries — into an **image**. You run that image and get a **container**. The image is the blueprint. The container is the running instance. You can run ten containers from the same image simultaneously.

---

## Lab 1 — Run your first container

You do not need to write any code for this. Docker Hub has thousands of pre-built images you can pull and run immediately.

```bash
docker run hello-world
```

Docker will:
1. Look for `hello-world` on your machine — it won't find it
2. Pull it from Docker Hub automatically
3. Run it and print a message
4. Exit

Expected output (key lines):

```
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
...
Hello from Docker!
This message shows that your installation appears to be working correctly.
```

**Now run something more interesting — Ubuntu inside a container:**

```bash
docker run -it ubuntu bash
```

- `-i` = interactive (keep stdin open)
- `-t` = allocate a terminal

You are now inside a container. Your prompt will change to something like `root@a3f2b1c4d5e6:/#`.

Try a few commands inside:

```bash
cat /etc/os-release    # shows Ubuntu version
ls /                   # the container's filesystem
hostname               # the container's ID, not your machine's hostname
whoami                 # root — we'll fix this in a later lab
```

Exit the container:

```bash
exit
```

The container stops when you exit. The Ubuntu image stays on your machine.

**See all containers (including stopped ones):**

```bash
docker ps -a
```

Expected output:

```
CONTAINER ID   IMAGE         COMMAND    CREATED         STATUS                     
a3f2b1c4d5e6   ubuntu        "bash"     2 minutes ago   Exited (0) 1 minute ago    
b8c3d9e1f2a4   hello-world   "/hello"   5 minutes ago   Exited (0) 5 minutes ago
```

---

## Lab 2 — Build the Flask app

Now you will build your own container image from a Dockerfile.

```bash
cd 03-containers/flask-app
```

**Look at the Dockerfile before building:**

```dockerfile
FROM python:3.12-slim          # start from an official Python image (slim = smaller)

WORKDIR /app                   # all following commands run from /app

COPY requirements.txt .        # copy the dependency list first (reason: caching — see Lab 4)
RUN pip install --no-cache-dir -r requirements.txt   # install dependencies

COPY app.py .                  # copy application code

EXPOSE 5000                    # document that the app listens on port 5000

CMD ["python", "app.py"]       # command to run when container starts
```

Each line creates a **layer**. Docker caches layers separately — if a layer has not changed, it reuses the cached version on the next build.

**Build the image:**

```bash
docker build -t flask-demo .
```

- `-t flask-demo` = tag (name) the image `flask-demo`
- `.` = the build context is the current directory (Docker sends everything here to the build engine)

Watch the output. You will see each step numbered:

```
[1/5] FROM python:3.12-slim
[2/5] WORKDIR /app
[3/5] COPY requirements.txt .
[4/5] RUN pip install --no-cache-dir -r requirements.txt
[5/5] COPY app.py .
```

The first build downloads the base image and installs packages. This takes 30–60 seconds.

**Check that your image exists:**

```bash
docker images
```

Expected output:

```
REPOSITORY    TAG       IMAGE ID       CREATED          SIZE
flask-demo    latest    a1b2c3d4e5f6   30 seconds ago   145MB
```

---

## Lab 3 — Run the container and test it

```bash
docker run -p 5000:5000 flask-demo
```

- `-p 5000:5000` = map port 5000 on your machine to port 5000 inside the container

The terminal will show the Flask server starting:

```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
```

**Open a second terminal and test the app:**

```bash
curl http://localhost:5000
```

Expected response:

```json
{
  "env": "development",
  "hostname": "a3f2b1c4d5e6",
  "message": "Hello from the container!"
}
```

- `message` — the app is running
- `hostname` — this is the container's ID, not your machine. Every container gets its own hostname.
- `env` — the `APP_ENV` environment variable, which we haven't set yet (Lab 5)

```bash
curl http://localhost:5000/health
```

Expected response:

```json
{"status": "ok"}
```

**Stop the container:**

Press `Ctrl+C` in the first terminal. The server stops.

---

## Lab 4 — Layer caching

This lab shows why the Dockerfile copies `requirements.txt` before `app.py`. It's not arbitrary — it's a performance optimization.

**Make a trivial change to app.py:**

Open `flask-app/app.py` and change the message string. For example:

```python
"message": "Hello from the container! v2",
```

Save the file.

**Rebuild:**

```bash
docker build -t flask-demo .
```

Watch the output carefully:

```
[1/5] FROM python:3.12-slim                      ✓ cached
[2/5] WORKDIR /app                               ✓ cached
[3/5] COPY requirements.txt .                    ✓ cached
[4/5] RUN pip install --no-cache-dir -r ...      ✓ cached    ← this is the slow step
[5/5] COPY app.py .                              ← runs fresh
```

The `pip install` step — which takes 30–60 seconds — is **cached and skipped** because `requirements.txt` did not change.

**Now try the other way around.**

If the Dockerfile had `COPY . .` at the top before pip install, any change to `app.py` would invalidate the pip install cache. Every rebuild would reinstall all packages from scratch.

The rule: **copy what changes rarely first (dependencies), then what changes often (code).**

---

## Lab 5 — Pass environment variables into a container

The app reads `APP_ENV` from the environment. Right now it defaults to `"development"`. You can override it at runtime without changing the image at all.

**Run it with background mode and an env variable:**

```bash
docker run -d -p 5000:5000 -e APP_ENV=production --name myapp flask-demo
```

- `-d` = detached (runs in background, gives you the terminal back)
- `-e APP_ENV=production` = set an environment variable inside the container
- `--name myapp` = give this container a name so you can refer to it

**Test it:**

```bash
curl http://localhost:5000
```

Expected response:

```json
{
  "env": "production",
  "hostname": "b4c5d6e7f8a9",
  "message": "Hello from the container!"
}
```

The `env` field now shows `production`. The image is the same — only the runtime config changed. This is how you run the same image in dev, staging, and production with different configurations.

---

## Lab 6 — Get a shell inside a running container

The container from Lab 5 is still running in the background.

**Check it:**

```bash
docker ps
```

Expected output:

```
CONTAINER ID   IMAGE        COMMAND            STATUS         PORTS                    NAMES
b4c5d6e7f8a9   flask-demo   "python app.py"    Up 2 minutes   0.0.0.0:5000->5000/tcp   myapp
```

**Open a shell inside the running container:**

```bash
docker exec -it myapp bash
```

You are now inside the container while the Flask app is running. Explore:

```bash
ls /app           # your app.py is here
env | grep APP    # see the environment variable you set
ps aux            # see the python process running
```

Exit the container shell without stopping it:

```bash
exit
```

The Flask app is still running.

**View the container's logs:**

```bash
docker logs myapp
```

**Follow logs live:**

```bash
docker logs -f myapp
```

Make a request in another terminal and watch the log line appear:

```bash
curl http://localhost:5000
```

Press `Ctrl+C` to stop following logs.

**Stop and remove the container:**

```bash
docker stop myapp
docker rm myapp
```

---

## Lab 7 — Production containers: security and size

So far you have been using a basic Dockerfile. The `production/` folder has two Dockerfiles to compare:

- `Dockerfile.insecure` — common bad patterns
- `Dockerfile.hardened` — production-grade

Both build the same Flask app. The difference is how they do it.

```bash
cd ../production
```

**Build both:**

```bash
docker build -f Dockerfile.insecure -t flask-insecure .
docker build -f Dockerfile.hardened -t flask-hardened .
```

> The hardened build uses `app.py` from the `flask-app/` folder. If you get a "file not found" error, run this from the `03-containers/` directory:
> ```bash
> docker build -f production/Dockerfile.insecure -t flask-insecure .
> docker build -f production/Dockerfile.hardened -t flask-hardened .
> ```

**Compare image sizes:**

```bash
docker images | grep flask
```

Expected output (sizes will vary slightly):

```
REPOSITORY       TAG       IMAGE ID       SIZE
flask-hardened   latest    c3d4e5f6a7b8   145MB
flask-insecure   latest    d4e5f6a7b8c9   1.01GB
flask-demo       latest    a1b2c3d4e5f6   145MB
```

The insecure image is ~7x larger. Why?

- `Dockerfile.insecure` uses `FROM python:3.12` — the full image with compilers, build tools, docs
- `Dockerfile.hardened` uses multi-stage build: installs packages in a builder stage, then copies only the installed packages into a fresh `python:3.12-slim` image — no build tools in the final image

**Compare who runs the process:**

```bash
docker run --rm flask-insecure whoami
```

Output:

```
root
```

```bash
docker run --rm flask-hardened whoami
```

Output:

```
appuser
```

Running as `root` inside a container is dangerous. If someone exploits your app, they get root access inside the container — and potentially beyond. The hardened image creates a dedicated non-root user with `useradd --system --no-create-home appuser`.

**Look at what is different in the Dockerfiles:**

| | Insecure | Hardened |
|---|---|---|
| Base image | `python:3.12` (1GB+) | `python:3.12-slim` |
| Build strategy | Single stage | Multi-stage |
| Runs as | root | appuser |
| Final image has pip/build tools | Yes | No |
| Image size | ~1GB | ~145MB |

---

## Lab 8 — Cleanup

Remove everything you built in these labs:

```bash
# Stop any running containers
docker stop $(docker ps -q) 2>/dev/null

# Remove all stopped containers
docker container prune -f

# Remove the images you built
docker rmi flask-demo flask-insecure flask-hardened 2>/dev/null

# See what's left
docker images
```

Or remove everything Docker has downloaded (aggressive — removes all images):

```bash
docker system prune -a
```

---

## What you learned

- A container image is a layered filesystem. A running container is an isolated process using that filesystem.
- `docker build` creates an image from a Dockerfile, layer by layer.
- `docker run -p` maps a port from your machine into the container.
- `-d` runs in the background. `docker exec -it` gets you a shell inside.
- `-e` injects environment variables at runtime — same image, different config.
- Layer order in the Dockerfile matters: stable things first, changing things last.
- Production containers are smaller (multi-stage builds), run as non-root, and do not include build tools.

**Next:** [04-kubernetes](../04-kubernetes/) — deploy containers to a cluster.
