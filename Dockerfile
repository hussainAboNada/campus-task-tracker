# syntax=docker/dockerfile:1
FROM python:3.13-slim AS verified
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY src/ ./src/
COPY tests/ ./tests/
RUN python -m unittest discover -s tests -v

FROM python:3.13-slim AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=8000 \
    DB_PATH=/data/tasks.db

RUN groupadd --gid 10001 tracker \
    && useradd --uid 10001 --gid 10001 --no-create-home tracker \
    && install -d -o tracker -g tracker /data

COPY --from=verified /app/src/ ./src/
USER tracker
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=4s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ['PORT'] + '/health', timeout=3).close()"]

CMD ["python", "src/server.py"]
