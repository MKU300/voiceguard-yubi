from voiceguard.detector import audit_transcript, highest_severity
from voiceguard.models import CallInput
import pytest

def test_critical_cannot_be_downgraded_by_medium_finding():
    findings = audit_transcript("Please share your password. You have no choice.")
    assert highest_severity(findings) == "critical"

def test_blank_transcript_rejected():
    with pytest.raises(ValueError):
        CallInput(call_id="x", transcript="   ")

def test_multiple_findings_are_preserved():
    findings = audit_transcript("Share your password and contact a@b.com")
    assert len(findings) >= 2
