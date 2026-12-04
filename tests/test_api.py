from concurrent.futures import ThreadPoolExecutor
import pytest

from fastapi.testclient import TestClient

from voiceguard.api import create_app
from voiceguard.store import AuditStore


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test_voiceguard.db"
    test_store = AuditStore(str(db_path))

    test_app = create_app(store=test_store)

    with TestClient(test_app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_audit_endpoint(client):
    response = client.post("/calls/audit", json={
        "call_id": "test-api-unique-001",
        "transcript": "Agent: Please share your password."
    })

    assert response.status_code == 200
    assert response.json()["highest_severity"] == "critical"


def test_duplicate_call_id_same_transcript(client):
    payload = {
        "call_id": "duplicate-same-001",
        "transcript": "Agent: Please share your password."
    }

    first = client.post("/calls/audit", json=payload)
    second = client.post("/calls/audit", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_duplicate_call_id_different_transcript(client):
    first = client.post("/calls/audit", json={
        "call_id": "duplicate-different-001",
        "transcript": "Agent: Please share your password."
    })

    second = client.post("/calls/audit", json={
        "call_id": "duplicate-different-001",
        "transcript": "Agent: Hello, how can I help you?"
    })

    assert first.status_code == 200
    assert second.status_code == 409


def test_invalid_request(client):
    response = client.post("/calls/audit", json={
        "call_id": "invalid-001",
        "transcript": ""
    })

    assert response.status_code == 422

def test_concurrent_duplicate_requests(client):
    payload = {
        "call_id": "concurrent-duplicate-001",
        "transcript": "Agent: Please share your password."
    }

    def submit_request():
        return client.post("/calls/audit", json=payload)

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(executor.map(
            lambda _: submit_request(),
            range(5)
        ))

    assert all(response.status_code == 200 for response in responses)

    results = [response.json() for response in responses]

    assert all(result == results[0] for result in results)
