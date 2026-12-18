import os
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).parent


class CalcHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            html = (BASE_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path != "/calc":
            self.send_error(404, "Not Found")
            return

        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8"))

        a = float(data.get("a", 0))
        b = float(data.get("b", 0))
        op = data.get("op", "+")

        if op == "+":
            result = a + b
        elif op == "-":
            result = a - b
        elif op == "*":
            result = a * b
        elif op == "/":
            if b == 0:
                self._send_json(400, {"error": "Cannot divide by zero"})
                return
            result = a / b
        else:
            self._send_json(400, {"error": "Invalid operator"})
            return

        self._send_json(200, {"result": result})


import os

if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer((host, port), CalcHandler)
    print(f"Server running at http://{host}:{port}")
    server.serve_forever()
