from fastapi.testclient import TestClient
from voiceguard.api import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_audit_endpoint():
    response = client.post("/calls/audit", json={
        "call_id": "test-api-unique-001",
        "transcript": "Agent: Please share your password."
    })
    assert response.status_code == 200
    assert response.json()["highest_severity"] == "critical"
