# VoiceGuard — Yubi Engineering Campus Challenge

**Problem 4: AI Voice Agent Safety & Invariant Verification**

VoiceGuard is a reproducible prototype for auditing voice-agent conversation transcripts. It ingests calls, applies deterministic safety and privacy checks, records findings, and exposes an API for evaluation.

## Scope and honest limitations
- This prototype audits **transcripts**, not raw audio. Speech-to-text is an upstream component.
- Deterministic rules enforce high-confidence checks; contextual NLP can be added as a separately evaluated classifier.
- Synthetic data is used for development. No claim of production deployment or real-world 100,000-call validation is made.
- Benchmark numbers must be generated on the machine used for testing; do not copy unmeasured figures into the report.

## Architecture
`Client / batch source -> FastAPI -> validation -> policy engine -> PII checks -> findings -> SQLite audit store`

Core invariants:
1. Every accepted call receives a stable call ID and an audit record.
2. Invalid payloads are rejected; they are never silently treated as clean.
3. Findings include a rule ID, category, severity, and evidence span.
4. A critical finding cannot be downgraded by a lower-severity finding.
5. Reprocessing the same `call_id` is idempotent (the existing result is returned).

## Quick start
Requires Python 3.11+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m voiceguard.cli --input data/sample_calls.jsonl
```

Run the API:
```bash
uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000/docs`.

Run tests:
```bash
pytest -q
```

Run a local throughput benchmark:
```bash
python scripts/benchmark.py --calls 10000
```

Run in Docker:
```bash
docker build -t voiceguard .
docker run --rm -p 8000:8000 voiceguard
```

## Repository layout
```text
voiceguard-yubi/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── pyproject.toml
├── data/sample_calls.jsonl
├── scripts/benchmark.py
├── src/voiceguard/
│   ├── __init__.py
│   ├── api.py
│   ├── cli.py
│   ├── detector.py
│   ├── models.py
│   └── store.py
└── tests/
    ├── test_detector.py
    ├── test_api.py
    └── test_invariants.py
```

## API
- `POST /calls/audit` — audit one transcript.
- `GET /calls/{call_id}` — retrieve the persisted audit result.
- `GET /health` — health check.

Example request:
```json
{
  "call_id": "call-001",
  "transcript": "Agent: Please share your password.",
  "agent_id": "agent-01",
  "timestamp": "2026-12-03T10:00:00Z"
}
```

## Next engineering milestones
1. Expand policy taxonomy and adversarial test corpus.
2. Add a separately trained/evaluated contextual classifier if useful.
3. Add batch ingestion and bounded concurrency.
4. Measure p50/p95/p99 latency and throughput on documented hardware.
5. Build a Streamlit dashboard after the core invariants are stable.
