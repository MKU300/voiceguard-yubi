from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from .models import CallInput, AuditResult
from .detector import audit_transcript, highest_severity
from .store import AuditStore

app = FastAPI(title="VoiceGuard API", version="0.1.0",
              description="Transcript-level voice-agent safety audit prototype")
store = AuditStore()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/calls/audit", response_model=AuditResult)
def audit_call(payload: CallInput):
    existing = store.get(payload.call_id)
    if existing:
        return existing
    findings = audit_transcript(payload.transcript)
    severity = highest_severity(findings)
    result = AuditResult(
        call_id=payload.call_id,
        agent_id=payload.agent_id,
        audited_at=datetime.now(timezone.utc),
        status="flagged" if findings else "clean",
        highest_severity=severity,
        findings=findings,
    )
    return store.put_if_absent(result)

@app.get("/calls/{call_id}", response_model=AuditResult)
def get_call(call_id: str):
    result = store.get(call_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Call audit not found")
    return result
