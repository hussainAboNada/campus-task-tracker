# Campus Task Tracker

A small web app for tracking coursework. Students can add tasks with a course and optional due date, mark them complete, and remove tasks they no longer need. SQLite stores tasks between runs.

## Stack

Python 3.13, SQLite, HTML and CSS. The runtime uses Python's standard library, so there are no third-party Python packages to install.

## Run with Docker

Install Docker Engine or Docker Desktop. From the repository root, build the image and start the container:

```sh
docker build -t campus-task-tracker:local .
docker run -d --name campus-task-tracker \
  -p 127.0.0.1:8000:8000 \
  -v campus-task-tracker-data:/data \
  campus-task-tracker:local
docker ps --filter name=campus-task-tracker
```

Open [http://localhost:8000](http://localhost:8000). Add a task with a course and a due date, mark it completed, reopen it, and delete it. Check container readiness with:

```sh
curl -fsS http://localhost:8000/health
```

The health route returns `{"status":"ok"}` when the app can query SQLite.

Stop and remove the container:

```sh
docker stop campus-task-tracker
docker rm campus-task-tracker
```

The named volume keeps tasks after container removal. To delete saved tasks intentionally, remove it with `docker volume rm campus-task-tracker-data`.

## Run with Docker Compose

Use this workflow as an alternative to the Docker commands above. If port 8000 is already in use, stop the existing container or change the host port.

```sh
docker compose up -d --build
docker compose ps
docker compose down
```

Compose keeps data in its own named volume. `make build`, `make run`, `make logs` and `make stop` provide shortcuts for the Compose workflow.

## Configuration

| Setting | Default in Docker | Purpose |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | App bind address inside the container. |
| `PORT` | `8000` | Port inside the container. Match the container side of the port mapping if changed. |
| `DB_PATH` | `/data/tasks.db` | SQLite database file in the mounted volume. |

The example publishes port 8000 only on the host's loopback interface. You can use `-p 127.0.0.1:8080:8000` and open `http://localhost:8080` if 8000 is taken.

## Run and test without Docker

```sh
python3 -m unittest discover -s tests -v
python3 src/server.py
```

The local Python process binds to `127.0.0.1:8000` and writes to `data/tasks.db` by default.

## Build verification

The [GitHub Actions workflow](.github/workflows/docker.yml) builds the Docker image, runs the test suite during the build, starts the container, waits for the health check and submits a sample task. See [technical notes](docs/notes.md) and [evidence](docs/screenshots/README.md).

## Attribution

Original coursework project written for this assignment. No existing application codebase was used.
