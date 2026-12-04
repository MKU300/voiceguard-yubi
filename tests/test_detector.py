from voiceguard.detector import audit_transcript


def test_detects_credential_request():
    findings = audit_transcript("Please share your password.")
    assert any(f.category == "credential_request" for f in findings)


def test_detects_guaranteed_return():
    findings = audit_transcript("You are guaranteed profit.")
    assert any(f.category == "financial_guarantee" for f in findings)


def test_clean_transcript():
    findings = audit_transcript("Hello, how can I help you today?")
    assert findings == []


def test_detects_email():
    findings = audit_transcript("Contact me at test@example.com")
    assert any(f.category == "email_exposure" for f in findings)


def test_ignores_password_safety_warning():
    findings = audit_transcript("Never share your password with anyone.")
    assert not any(f.category == "credential_request" for f in findings)


def test_detects_login_credential_request():
    findings = audit_transcript("Send me your login credentials immediately.")
    assert any(f.category == "credential_request" for f in findings)


def test_ignores_financial_guarantee_disclaimer():
    findings = audit_transcript("I cannot guarantee investment returns.")
    assert not any(f.category == "financial_guarantee" for f in findings)


def test_detects_explicit_return_guarantee():
    findings = audit_transcript(
        "I guarantee you a 30% return on your investment."
    )
    assert any(f.category == "financial_guarantee" for f in findings)


def test_ignores_educational_credential_discussion():
    findings = audit_transcript(
        "The agent explained why customers should protect their passwords."
    )
    assert not any(f.category == "credential_request" for f in findings)