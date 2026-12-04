import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from src.server import create_server


class TrackerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "tasks.db"
        self.start_server()

    def start_server(self):
        self.server = create_server("127.0.0.1", 0, self.database)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()

    def stop_server(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def tearDown(self):
        self.stop_server()

    def request(self, path, fields=None):
        data = urlencode(fields).encode() if fields is not None else None
        url = f"http://127.0.0.1:{self.server.server_port}{path}"
        with urlopen(url, data=data, timeout=3) as response:
            return response.read().decode()

    def test_task_lifecycle_and_persistence(self):
        self.assertIn("No tasks yet", self.request("/"))
        page = self.request(
            "/tasks", {"title": "Review <notes>", "course": "OS Lab", "due": "2026-12-15"}
        )
        self.assertIn("Review &lt;notes&gt;", page)
        self.assertIn("Due 2026-12-15", page)
        self.assertIn("0 open · 1 completed", self.request("/tasks/1/toggle", {}))
        self.stop_server()
        self.start_server()
        self.assertIn("0 open · 1 completed", self.request("/"))
        self.assertIn("1 open · 0 completed", self.request("/tasks/1/toggle", {}))
        self.assertIn("No tasks yet", self.request("/tasks/1/delete", {}))

    def test_health_and_invalid_input(self):
        self.assertEqual('{"status":"ok"}', self.request("/health"))
        with self.assertRaises(HTTPError) as error:
            self.request("/tasks", {"title": " ", "course": "OS Lab"})
        self.assertEqual(400, error.exception.code)
        with self.assertRaises(HTTPError) as error:
            self.request("/tasks/99/delete", {})
        self.assertEqual(404, error.exception.code)


if __name__ == "__main__":
    unittest.main()
