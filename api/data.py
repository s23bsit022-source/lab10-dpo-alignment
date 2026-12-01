from http.server import BaseHTTPRequestHandler
import json
import os

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        data_path = os.path.join(os.path.dirname(__file__), "..", "lab10_data.json")
        with open(data_path, "r", encoding="utf-8") as f:
            payload = f.read()
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(payload.encode("utf-8"))
