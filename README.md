# VoiceGuard — Voice Agent Safety Audit

**Yubi Engineering Campus Challenge · Problem 4: AI Voice Agent Safety & Invariant Verification**

VoiceGuard is an explainable prototype for auditing voice-agent conversation transcripts. It accepts a transcript, applies deterministic safety and privacy rules, stores an auditable result in SQLite, and exposes both a REST API and a web dashboard for review.

> **Scope:** VoiceGuard audits transcript text, not raw audio. Speech-to-text is an upstream responsibility. The included rules are deterministic prototype checks; they are not a substitute for human review or a comprehensive policy classifier.

## Highlights

- FastAPI endpoints for submitting, listing, and retrieving audits.
- Explainable findings with rule ID, category, severity, message, and matched evidence.
- Detection rules for credential requests, guaranteed-return language, coercive language, email exposure, and phone-number exposure.
- SQLite persistence with idempotent handling of repeated call IDs.
- Dashboard with audit metrics, severity distribution, transcript submission, findings, and audit history.
- Tests for detector behavior, API validation, persistence, duplicate requests, and core invariants.

## Dashboard preview

Run the API and open **http://127.0.0.1:8000/**. The dashboard is served by the same FastAPI application, so no separate frontend server or CORS setup is needed.

## Architecture

```text
Browser / API client
        |
        v
     FastAPI  ----------------------> Dashboard (HTML / CSS / JavaScript)
        |
        v
  Pydantic validation
        |
        v
  Deterministic policy engine
        |
        v
  Structured findings
        |
        v
  SQLite audit store
        |
        +----> Audit retrieval / dashboard metrics
```

### Core invariants

1. Every accepted call ID has a persisted audit result.
2. Invalid payloads are rejected rather than silently treated as clean.
3. Findings include a rule ID, category, severity, message, and evidence.
4. The highest severity is selected by an explicit severity ordering.
5. Repeating a call ID with the same transcript returns the existing result.
6. Reusing a call ID with a different transcript returns HTTP `409 Conflict`.

## Technology

- Python 3.11+
- FastAPI and Pydantic
- SQLite
- HTML, CSS, and vanilla JavaScript
- pytest and HTTPX for tests

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn voiceguard.api:app --reload --host 127.0.0.1 --port 8000
```

Open these URLs:

- Dashboard: http://127.0.0.1:8000/
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Run the tests:

```powershell
python -m pytest -v
```

Run the JSONL batch CLI:

```powershell
python -m voiceguard.cli --input data/sample_calls.jsonl
```

Run the local benchmark (record the output from your own machine):

```powershell
python scripts/benchmark.py --calls 10000
```

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/stats` | Aggregate metrics for up to the latest 500 audit records |
| `GET` | `/calls?limit=100` | List recent audit results (limit 1–500) |
| `POST` | `/calls/audit` | Audit and persist a transcript |
| `GET` | `/calls/{call_id}` | Retrieve one audit result |

### Example request

```bash
curl -X POST http://127.0.0.1:8000/calls/audit \
  -H "Content-Type: application/json" \
  -d '{
    "call_id": "demo-001",
    "agent_id": "agent-01",
    "transcript": "Please share your OTP so I can verify your bank account."
  }'
```

A successful response contains `call_id`, `agent_id`, `audited_at`, `status`, `highest_severity`, and a `findings` array. Invalid input returns `422`; a conflicting reuse of a call ID returns `409`; an unknown audit lookup returns `404`.

## Repository layout

```text
voiceguard-yubi/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── pyproject.toml
├── data/
│   └── sample_calls.jsonl
├── scripts/
│   └── benchmark.py
├── src/voiceguard/
│   ├── api.py
│   ├── cli.py
│   ├── detector.py
│   ├── models.py
│   ├── store.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
└── tests/
    ├── test_api.py
    ├── test_detector.py
    ├── test_invariants.py
    └── test_store.py
```

## Limitations and next steps

- Rules use regular expressions and limited negation handling; paraphrases and complex conversational context may be missed.
- Phone and email patterns are indicative and may produce false positives.
- Dashboard metrics summarize the latest 500 records returned by the API; they are intended for a local prototype.
- SQLite is suitable for a single-instance demonstration. A production deployment should consider PostgreSQL, queue-backed workers, authentication, access controls, retention policies, and monitoring.
- Any performance numbers must be measured and reported with the machine configuration and dataset details. No production-scale throughput claim is made here.
