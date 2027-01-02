"""Profiled read-only decoy with bounded internal telemetry forwarding."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import URLError
from honeytrap.decoy import respond

ASSET_ID=os.getenv("HONEYTRAP_ASSET_ID","asset-000")
PROFILE=os.getenv("HONEYTRAP_DECOY_PROFILE","web")
INGEST_URL=os.getenv("HONEYTRAP_INGEST_URL","")
LAB_ID=os.getenv("HONEYTRAP_LAB_ID","")

def forward(event):
    if not INGEST_URL or not LAB_ID: return False
    body=json.dumps(event).encode()
    req=Request(f"{INGEST_URL.rstrip('/')}/v1/labs/{LAB_ID}/events",data=body,
      headers={"Content-Type":"application/json"},method="POST")
    try:
        with urlopen(req,timeout=2) as response: return 200 <= response.status < 300
    except (URLError,TimeoutError,ValueError): return False

class Handler(BaseHTTPRequestHandler):
    def _serve(self,method):
        status,payload,event=respond(method,urlsplit(self.path).path,ASSET_ID,PROFILE)
        event["forwarded"]=forward(event)
        print(json.dumps(event,separators=(",",":")),flush=True)
        body=json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self): self._serve("GET")
    def do_POST(self): self._serve("POST")
    def log_message(self,fmt,*args): return

if __name__=="__main__":
    if PROFILE not in {"web","identity","files"}: raise SystemExit("Unsupported HONEYTRAP_DECOY_PROFILE")
    ThreadingHTTPServer(("0.0.0.0",8080),Handler).serve_forever()
