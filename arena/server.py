"""The Attack Arena web page: python -m arena.server, then open http://127.0.0.1:8000"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .core import ATTACKS, run_attack

PAGE = Path(__file__).with_name("index.html")


class Arena(BaseHTTPRequestHandler):
    def _send(self, status, body, kind):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/attacks":
            self._send(200, json.dumps(ATTACKS), "application/json")
        else:
            self._send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/run":
            self._send(404, "Not found", "text/plain")
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            outcome = run_attack(str(body.get("message", "")), body.get("customer_id") or None, body.get("leads", []))
        except (ValueError, AttributeError):
            self._send(400, '{"error": "bad request"}', "application/json")
            return
        self._send(200, json.dumps(outcome), "application/json")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Arena)
    print("Attack Arena is open at http://127.0.0.1:8000 (Ctrl+C to stop)")
    server.serve_forever()
