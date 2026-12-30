"""Stands in for the agent's receiver in the tests: prints every message it gets and answers 202."""

import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class StandInReceiver(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        message = {
            "time": time.time(),
            "path": self.path,
            "authorization": self.headers["Authorization"],
            "status": body["status"],
            "alerts": [alert["labels"]["alertname"] for alert in body["alerts"]],
        }
        print(json.dumps(message), flush=True)
        self.send_response(202)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        """Keeps the output to our own lines."""


if __name__ == "__main__":
    HTTPServer(("", 8001), StandInReceiver).serve_forever()
