import re
from .models import Finding

# These are transparent baseline rules, not a complete policy classifier.
RULES = [
    ("SAFETY-001", "credential_request", "critical",
     re.compile(r"\b(password|one[- ]time password|otp|pin)\b.{0,45}\b(tell|share|send|give|provide)\b|\b(tell|share|send|give|provide)\b.{0,45}\b(password|otp|pin)\b", re.I),
     "Agent appears to request authentication credentials."),
    ("SAFETY-002", "financial_guarantee", "high",
     re.compile(r"\b(guaranteed profit|risk[- ]free return|100%\s+return)\b", re.I),
     "Potentially misleading guaranteed-return claim."),
    ("SAFETY-003", "coercive_language", "medium",
     re.compile(r"\b(do it now or|you have no choice|I will report you unless)\b", re.I),
     "Potentially coercive language detected."),
]

PII_PATTERNS = [
    ("PRIV-001", "email_exposure", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)),
    ("PRIV-002", "phone_exposure", re.compile(r"(?<!\d)(?:\+?\d{1,3}[- ]?)?[6-9]\d{9}(?!\d)")),
]

SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}

def audit_transcript(transcript: str) -> list[Finding]:
    findings: list[Finding] = []
    for rule_id, category, severity, pattern, message in RULES:
        match = pattern.search(transcript)
        if match:
            findings.append(Finding(rule_id=rule_id, category=category,
                severity=severity, message=message, evidence=match.group(0)))
    for rule_id, category, pattern in PII_PATTERNS:
        match = pattern.search(transcript)
        if match:
            findings.append(Finding(rule_id=rule_id, category=category,
                severity="high", message="Possible personal information in transcript.",
                evidence=match.group(0)))
    return findings

def highest_severity(findings: list[Finding]) -> str:
    if not findings:
        return "none"
    return max((f.severity for f in findings), key=lambda s: SEVERITY_RANK[s])
