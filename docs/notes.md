# Technical notes

## Docker

The development environment has no Docker engine available. I verified the application locally with Python and added a GitHub Actions job for Docker build and runtime verification. The image sets an explicit bind address so Docker can forward requests to the application, runs as an unprivileged user and stores SQLite data in a named volume. The local tests verified that completed tasks survive a service restart. Docker verification remains pending until the workflow runs on GitHub or the container is tested on a Docker host.

## Git and GitHub

I committed the application, tests, Docker configuration, CI and documentation separately. This made it clear which change introduced each part of the project and allows the same work to be pushed to GitHub with its history intact.
