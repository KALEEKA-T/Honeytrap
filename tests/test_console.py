from fastapi.testclient import TestClient
from honeytrap.api import app

def test_research_console_is_served():
    client=TestClient(app)
    response=client.get("/console/")
    assert response.status_code==200
    assert "HONEYTRAP" in response.text
    assert "Research console" in response.text

def test_console_contains_interactive_controls():
    client=TestClient(app)
    response=client.get("/console/")
    assert 'id="create"' in response.text
    assert 'id="scenario"' in response.text
    assert 'id="experiment"' in response.text
