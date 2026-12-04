# VoiceGuard AI — Yubi Engineering Campus Challenge (Problem 4)

A prototype platform to audit structured voice-agent transcripts for configurable safety and policy issues. It uses FastAPI, Pydantic, a deterministic rule engine, SQLite, Streamlit, and Pytest.

**Scope:** transcript auditing only; no speech-to-text. Example rules are engineering demonstrations, not legal advice or a certification of compliance.

## Run locally
Python 3.11 recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```
In another terminal: `streamlit run dashboard/app.py`

- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

## One-command Docker execution
`docker compose up --build`

## Example API request
```bash
curl -X POST http://localhost:8000/audit -H "Content-Type: application/json" -d '{"call_id":"demo-001","agent_id":"agent-01","turns":[{"speaker":"agent","text":"Please tell me your OTP."}],"required_disclosures":[]}'
```

## Generate and benchmark synthetic data
```bash
python scripts/generate_dataset.py --calls 1000 --output data/sample_calls.jsonl
python scripts/benchmark.py --input data/sample_calls.jsonl --base-url http://localhost:8000
```
Benchmark results are machine-dependent. Record the actual environment and measured values; never invent metrics.

## Tests
`pytest -q`

## Invariants
1. Each accepted call returns exactly one audit result.
2. Identical inputs and policy versions produce deterministic results.
3. Findings use known rule identifiers and severities.
4. No findings means explicit `pass`.
5. Raw transcript text is not persisted by the audit store.
6. Invalid request schemas are rejected at the API boundary.

## Scale-up considerations
The prototype processes requests synchronously and uses SQLite. At higher concurrency, likely bottlenecks include API worker capacity, CPU-bound text scanning, and SQLite write contention. A production evolution would use a durable queue, stateless worker replicas, managed/partitioned storage, batch writes, authentication, encryption, retention controls, observability, and human review for ambiguous findings. Validate bottlenecks with representative load tests.
