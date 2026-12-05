import logging
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .models import CallInput, AuditResult
from .detector import audit_transcript, highest_severity
from .store import AuditStore

logger = logging.getLogger("voiceguard.api")
STATIC_DIR = Path(__file__).parent / "static"


def create_app(store: AuditStore | None = None) -> FastAPI:
    app = FastAPI(
        title="VoiceGuard API",
        version="0.2.0",
        description="Explainable transcript-level voice-agent safety audit prototype",
    )
    audit_store = store if store is not None else AuditStore()
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/stats")
    def get_stats():
        records = audit_store.list_recent(limit=500)
        total = len(records)
        flagged = sum(record.status == "flagged" for record in records)
        clean = sum(record.status == "clean" for record in records)
        severity_counts = {severity: 0 for severity in ("critical", "high", "medium", "low")}
        finding_total = 0
        for record in records:
            for finding in record.findings:
                finding_total += 1
                if finding.severity in severity_counts:
                    severity_counts[finding.severity] += 1
        critical_calls = sum(
            record.highest_severity == "critical" for record in records
        )
        return {
            "total_calls": total,
            "flagged_calls": flagged,
            "clean_calls": clean,
            "critical_calls": critical_calls,
            "flagged_rate": round((flagged / total) * 100, 1) if total else 0,
            "total_findings": finding_total,
            "severity_counts": severity_counts,
        }

    @app.get("/calls", response_model=list[AuditResult])
    def list_calls(limit: int = Query(default=100, ge=1, le=500)):
        return audit_store.list_recent(limit=limit)

    @app.post("/calls/audit", response_model=AuditResult)
    def audit_call(payload: CallInput):
        existing = audit_store.get(payload.call_id)
        if existing:
            if audit_store.get_transcript(payload.call_id) != payload.transcript:
                raise HTTPException(
                    status_code=409,
                    detail="Call ID already exists with a different transcript",
                )
            logger.info("Returning existing audit for call_id=%s", payload.call_id)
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
        saved_result = audit_store.put_if_absent(result, payload.transcript)

        if audit_store.get_transcript(payload.call_id) != payload.transcript:
            raise HTTPException(
                status_code=409,
                detail="Call ID already exists with a different transcript",
            )
        logger.info(
            "Audit completed call_id=%s status=%s findings=%d severity=%s",
            payload.call_id, saved_result.status, len(saved_result.findings),
            saved_result.highest_severity,
        )
        return saved_result

    @app.get("/calls/{call_id}", response_model=AuditResult)
    def get_call(call_id: str):
        result = audit_store.get(call_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Call audit not found")
        return result

    return app


app = create_app()
