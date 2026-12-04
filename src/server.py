import os
import sqlite3
from contextlib import closing
from datetime import date
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent


def connect(database):
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(database):
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(database)) as connection, connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                course TEXT NOT NULL,
                due TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )"""
        )


def task_card(task):
    task_id = task["id"]
    done = task["done"]
    status = "Completed" if done else "Open"
    action = "Reopen" if done else "Complete"
    due = f' · Due {escape(task["due"])}' if task["due"] else ""
    return f"""
      <li class="task">
        <div><strong>{escape(task["title"])}</strong>
          <p>{escape(task["course"])}{due} · {status}</p></div>
        <div class="actions">
          <form method="post" action="/tasks/{task_id}/toggle">
            <button type="submit" class="secondary">{action}</button>
          </form>
          <form method="post" action="/tasks/{task_id}/delete">
            <button type="submit" class="delete">Delete</button>
          </form>
        </div>
      </li>"""


class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, content_type, body):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health":
            try:
                with closing(connect(self.server.database)) as connection:
                    connection.execute("SELECT 1 FROM tasks LIMIT 1").fetchone()
            except sqlite3.Error:
                self.send_content(503, "application/json", '{"status":"unavailable"}')
                return
            self.send_content(200, "application/json", '{"status":"ok"}')
        elif path == "/styles.css":
            self.send_content(200, "text/css; charset=utf-8", self.server.styles)
        elif path == "/":
            with closing(connect(self.server.database)) as connection:
                tasks = connection.execute(
                    "SELECT * FROM tasks ORDER BY done, due = '', due, id DESC"
                ).fetchall()
            completed = sum(task["done"] for task in tasks)
            cards = "".join(map(task_card, tasks))
            if not cards:
                cards = '<li class="empty">No tasks yet. Add your first assignment above.</li>'
            page = self.server.template.replace(
                "{{summary}}", f"{len(tasks) - completed} open · {completed} completed"
            ).replace("{{tasks}}", cards)
            self.send_content(200, "text/html; charset=utf-8", page)
        else:
            self.send_error(404)

    def do_POST(self):
        path = urlsplit(self.path).path
        if path == "/tasks":
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self.send_error(400, "Invalid request length")
                return
            if size < 1 or size > 4096:
                self.send_error(400, "Invalid form size")
                return
            try:
                fields = parse_qs(self.rfile.read(size).decode("utf-8"), keep_blank_values=True)
                title = fields.get("title", [""])[0].strip()
                course = fields.get("course", [""])[0].strip()
                due = fields.get("due", [""])[0]
                if due:
                    due = date.fromisoformat(due).isoformat()
            except (UnicodeDecodeError, ValueError):
                self.send_error(400, "Invalid form data or due date")
                return
            if not (1 <= len(title) <= 100 and 1 <= len(course) <= 60):
                self.send_error(400, "Enter a task title and course within the form limits")
                return
            with closing(connect(self.server.database)) as connection, connection:
                connection.execute(
                    "INSERT INTO tasks (title, course, due) VALUES (?, ?, ?)",
                    (title, course, due),
                )
        else:
            parts = path.strip("/").split("/")
            if (
                len(parts) != 3
                or parts[0] != "tasks"
                or not parts[1].isascii()
                or not parts[1].isdigit()
                or len(parts[1]) > 18
                or parts[2] not in ("toggle", "delete")
            ):
                self.send_error(404)
                return
            with closing(connect(self.server.database)) as connection, connection:
                if parts[2] == "toggle":
                    result = connection.execute(
                        "UPDATE tasks SET done = 1 - done WHERE id = ?", (int(parts[1]),)
                    )
                else:
                    result = connection.execute(
                        "DELETE FROM tasks WHERE id = ?", (int(parts[1]),)
                    )
            if not result.rowcount:
                self.send_error(404, "Task not found")
                return
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


def create_server(host, port, database):
    initialize(database)
    server = ThreadingHTTPServer((host, port), Handler)
    server.database = database
    server.template = (ROOT / "index.html").read_text(encoding="utf-8")
    server.styles = (ROOT / "styles.css").read_text(encoding="utf-8")
    return server


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    database = Path(os.environ.get("DB_PATH", "data/tasks.db"))
    with create_server(host, port, database) as server:
        print(f"Campus Task Tracker listening on {host}:{server.server_port}", flush=True)
        server.serve_forever()
