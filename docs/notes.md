# Technical notes

## Docker

The development environment has no Docker engine available. I verified the application locally with Python and added a GitHub Actions job for Docker build and runtime verification. The image sets an explicit bind address so Docker can forward requests to the application, runs as an unprivileged user and stores SQLite data in a named volume. The local tests verified that completed tasks survive a service restart. The GitHub Actions workflow later built the image, ran the container and received a successful response from the health route.

## Git and GitHub

The project files were uploaded to GitHub together. The Docker workflow was then added and corrected in separate commits.

## Assignment 3 deployment

The project was deployed on 25 December 2026 in GitHub Codespaces, a cloud Linux environment. It is not a traditional VPS.

- **Provider:** The suggested provider, Claw Cloud Run, closed in May 2026. Azure for Students did not accept the account. Codespaces was used because it includes Git and Docker and needed no payment card.
- **Editor connection:** The browser editor did not connect while its tab was in the background. It connected after the tab was reloaded and kept in front.
- **Port forwarding:** The container answered on port 8000 inside the codespace, but its forwarded address failed at first because the port was not detected. Adding port 8000 in the Ports panel fixed it.
- **Saved data:** A sample task was still present after the container was restarted, so the named volume kept the data.
- **Limits:** The forwarded address is private to the GitHub account and works only while the codespace is running. A permanent public address needs a VPS.
