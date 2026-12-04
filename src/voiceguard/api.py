
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from .models import CallInput, AuditResult
from .detector import audit_transcript, highest_severity
from .store import AuditStore


def create_app(store: AuditStore | None = None) -> FastAPI:
    app = FastAPI(
        title="VoiceGuard API",
        version="0.1.0",
        description="Transcript-level voice-agent safety audit prototype"
    )

    audit_store = store if store is not None else AuditStore()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/calls/audit", response_model=AuditResult)
    def audit_call(payload: CallInput):
        existing = audit_store.get(payload.call_id)

        if existing:
            if audit_store.get_transcript(payload.call_id) != payload.transcript:
                raise HTTPException(
                    status_code=409,
                    detail="Call ID already exists with a different transcript"
                )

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

        saved_result = audit_store.put_if_absent(
            result,
            payload.transcript
        )

        if audit_store.get_transcript(payload.call_id) != payload.transcript:
            raise HTTPException(
                status_code=409,
                detail="Call ID already exists with a different transcript"
            )

        return saved_result

    @app.get("/calls/{call_id}", response_model=AuditResult)
    def get_call(call_id: str):
        result = audit_store.get(call_id)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Call audit not found"
            )

        return result

    return app


# Production application uses the persistent database.
app = create_app()
