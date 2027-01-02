from honeytrap.adaptive import select_profile


def event(asset, kind):
    return {"asset_id": asset, "kind": kind, "synthetic": True}


def test_identity_evidence_selects_identity():
    result = select_profile([event("a", "service_discovery"),
                             event("a", "identity_probe"), event("a", "mfa_probe")], "a")
    assert result["selected_profile"] == "identity"
    assert result["decision"] == "adaptive"


def test_document_evidence_selects_files():
    result = select_profile([event("a", "document_access"), event("a", "share_probe")], "a")
    assert result["selected_profile"] == "files"


def test_insufficient_evidence_uses_safe_default():
    result = select_profile([event("a", "identity_probe")], "a")
    assert result["selected_profile"] == "web"
    assert result["decision"] == "safe-default"


def test_other_assets_do_not_influence_selection():
    result = select_profile([event("b", "identity_probe"), event("b", "mfa_probe"),
                             event("a", "document_access"), event("a", "share_probe")], "a")
    assert result["selected_profile"] == "files"


def test_unknown_signals_are_ignored():
    result = select_profile([event("a", "unknown"), event("a", "unmapped")], "a")
    assert result["selected_profile"] == "web"
    assert result["confidence"] == 0.0


def test_newer_evidence_has_more_weight():
    result = select_profile([event("a", "document_access"), event("a", "document_access"),
                             event("a", "identity_probe"), event("a", "mfa_probe")], "a")
    assert result["selected_profile"] == "identity"


def test_policy_parameters_are_validated():
    try:
        select_profile([], "a", decay=0)
    except ValueError as exc:
        assert "decay" in str(exc)
    else:
        raise AssertionError("Expected invalid decay to be rejected")
