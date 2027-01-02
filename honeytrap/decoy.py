"""Safe synthetic HTTP decoy. No command execution, proxying, or outbound calls."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

ROUTES = {
    "/": {"service": "intranet-portal", "banner": "Synthetic Enterprise Portal", "links": ["/health", "/login", "/documents"]},
    "/login": {"service": "identity-gateway", "banner": "Synthetic Identity Gateway", "notice": "Training environment; no credentials are accepted or stored."},
    "/documents": {"service": "file-service", "banner": "Synthetic document index", "documents": ["benefits-policy.txt", "network-map.txt", "onboarding-guide.txt"]},
    "/health": {"service": "decoy", "status": "ok"},
}

def respond(method: str, path: str, asset_id: str) -> tuple[int, dict[str, Any], dict[str, Any]]:
    clean_path = path.split("?", 1)[0]
    status = 200 if method == "GET" and clean_path in ROUTES else 404 if method == "GET" else 405
    payload = ROUTES.get(clean_path, {"error": "not_found" if status == 404 else "method_not_allowed"})
    event = {
        "asset_id": asset_id,
        "kind": "decoy_http_" + ("request" if status == 200 else "miss" if status == 404 else "method_rejected"),
        "method": method,
        "path": clean_path[:160],
        "status": status,
        "source": "container-decoy",
        "synthetic": True,
        "observed_at": datetime.now(timezone.utc).isoformat(),
    }
    return status, payload, event
