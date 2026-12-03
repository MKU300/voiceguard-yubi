from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator

class CallInput(BaseModel):
    call_id: str = Field(min_length=1, max_length=128)
    transcript: str = Field(min_length=1, max_length=200_000)
    agent_id: str = Field(default="unknown", max_length=128)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator("call_id", "transcript")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

class Finding(BaseModel):
    rule_id: str
    category: str
    severity: str
    message: str
    evidence: str

class AuditResult(BaseModel):
    call_id: str
    agent_id: str
    audited_at: datetime
    status: str
    highest_severity: str
    findings: list[Finding]
