from honeytrap.decoy import respond

def test_web_profile_has_portal_route():
    status,payload,event=respond("GET","/","asset-000","web")
    assert status==200 and payload["service"]=="intranet-portal"
    assert event["profile"]=="web"

def test_identity_profile_is_separate():
    status,payload,event=respond("GET","/login","asset-002","identity")
    assert status==200 and payload["service"]=="identity-gateway"
    assert event["asset_id"]=="asset-002"

def test_files_profile_is_separate():
    status,payload,event=respond("GET","/documents","asset-003","files")
    assert status==200 and payload["service"]=="file-service"
    assert event["profile"]=="files"

def test_cross_profile_route_is_not_exposed():
    status,payload,_=respond("GET","/documents","asset-000","web")
    assert status==404 and payload["error"]=="not_found"

def test_mutating_methods_are_rejected():
    status,_,event=respond("POST","/login","asset-002","identity")
    assert status==405 and event["kind"]=="decoy_http_method_rejected"
