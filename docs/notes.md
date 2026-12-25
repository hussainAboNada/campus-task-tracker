# Technical notes

## Docker

The development environment has no Docker engine available. I verified the application locally with Python and added a GitHub Actions job for Docker build and runtime verification. The image sets an explicit bind address so Docker can forward requests to the application, runs as an unprivileged user and stores SQLite data in a named volume. The local tests verified that completed tasks survive a service restart. The GitHub Actions workflow later built the image, ran the container and received a successful response from the health route.

## Git and GitHub

The project files were uploaded to GitHub together. The Docker workflow was then added and corrected in separate commits.

## Assignment 3 deployment

The project was deployed on 25 December 2026 on GitHub Codespaces. It is a cloud Linux machine, not a normal VPS.

- **Choosing the server:** Claw Cloud Run was the first choice, but it closed in May 2026. Azure for Students did not accept the account. GitHub Codespaces was used because it is free to start, needs no bank card, and already has Git and Docker.
- **The editor did not open:** The Codespaces page did not connect when its tab was in the background. It worked after reloading the page and keeping the tab open in front.
- **The link did not work at first:** The app was running on port 8000, but the link did not open. Codespaces had not found the port. Adding port 8000 by hand in the Ports tab fixed it.
- **Saving the data:** A task was added and then the container was restarted. The task was still there because the data is saved in a Docker volume.
- **What is still missing:** The link is private and works only when the codespace is running. A link that is always open needs a real VPS. The steps for that are in the README.
