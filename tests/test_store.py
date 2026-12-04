
from datetime import datetime, timezone

from voiceguard.models import AuditResult, Finding
from voiceguard.store import AuditStore


def make_result(call_id="call-001"):
    return AuditResult(
        call_id=call_id,
        agent_id="agent-001",
        audited_at=datetime.now(timezone.utc),
        status="flagged",
        highest_severity="high",
        findings=[
            Finding(
                rule_id="CREDENTIAL_REQUEST",
                category="security",
                severity="high",
                message="Agent requested sensitive credentials",
                evidence="Please share your password",
            )
        ],
    )


def test_store_saves_and_retrieves_audit(tmp_path):
    db_path = tmp_path / "test.db"
    store = AuditStore(str(db_path))

    result = make_result()

    store.put_if_absent(result)
    retrieved = store.get("call-001")

    assert retrieved == result


def test_store_returns_none_for_unknown_call_id(tmp_path):
    db_path = tmp_path / "test.db"
    store = AuditStore(str(db_path))

    assert store.get("unknown-call") is None


def test_store_does_not_overwrite_existing_audit(tmp_path):
    db_path = tmp_path / "test.db"
    store = AuditStore(str(db_path))

    original = make_result()
    store.put_if_absent(original)

    duplicate = make_result()
    duplicate.agent_id = "different-agent"

    stored = store.put_if_absent(duplicate)

    assert stored == original
    assert stored.agent_id == "agent-001"

def test_store_supports_in_memory_database():
    store = AuditStore(":memory:")

    result = make_result()
    store.put_if_absent(result)

    retrieved = store.get("call-001")

    assert retrieved == result
