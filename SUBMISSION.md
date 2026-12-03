# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Manthan K. Ugale  
**Institution & Roll Identifier:** [College Name | Roll Number]  
**GitHub Repository Link:** [Repository URL]  
**Target Commit Hash:** [7–40 character SHA]

## 1. Problem Definition
The system audits autonomous voice-agent call transcripts to identify policy violations, unsafe agent behavior, and exposure of personal information. The prototype focuses on reliable, explainable transcript-level checks and a reproducible audit trail.

## 2. Solution Approach with use case
A call record is submitted through an API or batch input. The service validates the record, normalizes the transcript, evaluates configured safety rules, detects selected PII patterns, assigns severity, and stores the result. Reviewers can retrieve an audit by call ID. Deterministic checks are used for high-confidence controls because they are reproducible and testable.

## 3. User Interface Design
The initial interface is an OpenAPI/Swagger API at `/docs`. A dashboard can be added to summarize total calls, violation categories, severity distribution, and trends.

## 4. System Architecture & Technical Approach
Python and FastAPI provide a lightweight API boundary. Pydantic validates input. A modular policy engine evaluates transcript rules and returns structured findings. SQLite provides a simple local audit store for the prototype. The design separates ingestion, detection, and persistence so each component can be tested independently.

## 5. Invariants, Concurrency & Edge Conditions
The intended invariants are: invalid input is rejected; every accepted call is auditable; findings contain rule IDs and severity; duplicate call IDs are idempotent; and critical findings cannot be downgraded. Tests cover empty transcripts, malformed records, repeated IDs, multiple findings, and adversarial phrasing. SQLite is suitable for the local prototype; a production deployment would require a server database and queue-backed workers.

## 6. Empirical Benchmarks & Performance Metrics
[Run `python scripts/benchmark.py --calls 10000` and insert the measured throughput and latency here.] Record CPU, RAM, OS, Python version, call count, and transcript-size distribution. No production-scale performance claim is made from synthetic local tests.

## 7. Trade-Off Analysis & Scalability Limits
Deterministic rules improve explainability and repeatability but can miss paraphrases and context-dependent violations. More contextual detection can improve recall but adds model latency and false-positive risk. At 10× load, the next steps are queue-based ingestion, horizontally scaled stateless workers, PostgreSQL, batched writes, and metrics-based autoscaling.

## 8. AI Assistance Audit Log
Tools used: [List the actual AI assistants and development utilities used.]  
Flawed suggestion and correction: [Document one real instance observed during development. For example, record a proposed rule that incorrectly flags a safe quoted example, explain the failing test, and document the actual correction. Do not claim this occurred unless it did.]
