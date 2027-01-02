"""Profiled synthetic HTTP decoys; no credentials, commands, or outbound calls."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

PROFILES = {
    "web": {
        "/": {"service":"intranet-portal","banner":"Synthetic Enterprise Portal","links":["/health","/status"]},
        "/status": {"service":"portal-status","status":"operational"},
    },
    "identity": {
        "/login": {"service":"identity-gateway","banner":"Synthetic Identity Gateway","notice":"No credentials are accepted or stored."},
        "/mfa": {"service":"mfa-service","notice":"Synthetic MFA endpoint; no challenge is issued."},
    },
    "files": {
        "/documents": {"service":"file-service","banner":"Synthetic document index","documents":["benefits-policy.txt","network-map.txt","onboarding-guide.txt"]},
        "/share": {"service":"sharing-service","notice":"Synthetic share listing; no files are served."},
    },
}

def respond(method: str, path: str, asset_id: str, profile: str = "web") -> tuple[int, dict[str, Any], dict[str, Any]]:
    if profile not in PROFILES:
        raise ValueError("Unsupported decoy profile")
    clean_path=path.split("?",1)[0]
    routes=PROFILES[profile]
    if clean_path == "/health" and method == "GET":
        status,payload=200,{"service":f"{profile}-decoy","status":"ok"}
    elif method == "GET" and clean_path in routes:
        status,payload=200,routes[clean_path]
    else:
        status=404 if method=="GET" else 405
        payload={"error":"not_found" if status==404 else "method_not_allowed"}
    event={
        "asset_id":asset_id,
        "kind":"decoy_http_"+("request" if status==200 else "miss" if status==404 else "method_rejected"),
        "method":method,"path":clean_path[:160],"status":status,
        "source":"container-decoy","synthetic":True,"profile":profile,
        "observed_at":datetime.now(timezone.utc).isoformat(),
    }
    return status,payload,event
