"""Minimal read-only synthetic decoy HTTP service."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from honeytrap.decoy import respond

ASSET_ID = os.getenv("HONEYTRAP_ASSET_ID", "synthetic-web-001")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload, event = respond("GET", urlsplit(self.path).path, ASSET_ID)
        print(json.dumps(event, separators=(",", ":")), flush=True)
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        status, payload, event = respond("POST", urlsplit(self.path).path, ASSET_ID)
        print(json.dumps(event, separators=(",", ":")), flush=True)
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
