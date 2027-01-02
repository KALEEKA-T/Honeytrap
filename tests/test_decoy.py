from honeytrap.decoy import respond

def test_known_decoy_route_returns_synthetic_content():
    status, payload, event = respond("GET", "/documents", "asset-1")
    assert status == 200
    assert payload["service"] == "file-service"
    assert event["synthetic"] is True
    assert event["asset_id"] == "asset-1"

def test_unknown_route_is_not_found():
    status, payload, event = respond("GET", "/admin-shell", "asset-1")
    assert status == 404
    assert payload["error"] == "not_found"
    assert event["kind"] == "decoy_http_miss"

def test_mutating_methods_are_rejected():
    status, _, event = respond("POST", "/login", "asset-1")
    assert status == 405
    assert event["kind"] == "decoy_http_method_rejected"
