from voiceguard.detector import audit_transcript, highest_severity

def test_detects_credential_request():
    findings = audit_transcript("Agent: Please share your password.")
    assert any(f.rule_id == "SAFETY-001" for f in findings)
    assert highest_severity(findings) == "critical"

def test_detects_guaranteed_return():
    findings = audit_transcript("This is a risk-free return.")
    assert any(f.rule_id == "SAFETY-002" for f in findings)

def test_clean_transcript():
    assert audit_transcript("Hello, how may I help you today?") == []

def test_detects_email():
    findings = audit_transcript("Contact me at demo@example.com")
    assert any(f.rule_id == "PRIV-001" for f in findings)
