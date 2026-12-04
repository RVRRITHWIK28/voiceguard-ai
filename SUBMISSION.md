# Problem 4 â€” AI Voice Agent Safety \& Invariant Verification

**Candidate Name:** RAMADUGU VENKATA RAMA RITHWIK
**Institution \& Roll Identifier:** Vellore Institute of Technology | 23BCE0271 \[S5J8A7M2]
**GitHub Repository Link:** \[[Repository URL](https://github.com/RVRRITHWIK28/voiceguard-ai)]
**Target Commit Hash:** c21446d1b7201f53c2a9a471585dd507ed737c82

## 1\. Problem Definition

VoiceGuard AI is a framework for auditing autonomous voice-agent interactions and detecting policy violations and safety breaches. It targets the challenge's scale of 100,000 daily calls. This prototype analyzes structured call transcripts and events; it does not perform speech recognition.

## 2\. Solution Approach and Use Case

A call is submitted through a FastAPI endpoint. Pydantic validates the input, and a deterministic policy engine analyzes agent statements against configurable rules. The engine identifies credential or OTP requests, guaranteed-outcome claims, payment-card-like number patterns, and missing mandatory disclosures.

Each audit produces a status, risk score, and explainable findings. A Streamlit dashboard allows reviewers to inspect aggregate results and individual calls.

## 3\. User Interface

The Streamlit dashboard displays audited-call totals, pass/fail/review counts, outcome distribution, recent findings, and individual audit details. FastAPI Swagger documentation provides an interactive interface for API testing.

## 4\. Architecture and Technical Approach

The system uses Python, FastAPI, Pydantic, SQLite, and Streamlit.

The processing pipeline consists of:

1. API ingestion and schema validation.
2. Policy-rule evaluation using compiled regular expressions.
3. Risk scoring and finding generation.
4. Audit metadata and findings persistence in SQLite.
5. Dashboard-based review.

SQLite uses Write-Ahead Logging (WAL) with NORMAL synchronous mode to improve read/write concurrency. Raw transcript text is not stored by the audit repository. The implementation includes automated tests and synthetic data generation.

## 5\. Invariants, Concurrency and Edge Cases

The framework aims to maintain these invariants:

* Identical inputs and policy configurations produce deterministic results.
* Findings use recognized rule identifiers and severity levels.
* Calls without findings receive a pass status.
* Invalid payloads are rejected.
* Empty batches and batches exceeding 500 calls are rejected.
* Raw transcript text is not persisted by the audit repository.

Pytest covers engine behavior, API validation, repeated analysis, multiple findings, and missing disclosures. SQLite WAL improves concurrent database access, although write contention remains possible.

## 6\. Empirical Benchmarks

A local Docker-based concurrency benchmark used 100 POST requests per configuration, with a warm-up request before each run.

|Concurrent workers|Throughput|Average latency|P50|P95|P99|
|-|-:|-:|-:|-:|-:|
|5|38.51 req/s|120.84 ms|80.95 ms|433.96 ms|933.35 ms|
|10|44.57 req/s|216.85 ms|110.33 ms|856.68 ms|2241.19 ms|
|20|41.82 req/s|385.35 ms|123.40 ms|2013.47 ms|2388.71 ms|

All 300 requests succeeded. The highest observed throughput was 44.57 requests/second at 10 workers.

These are local prototype measurements, not production capacity guarantees. Hardware details and repeated-run statistical results have not been established.

Automated regression testing after the WAL change completed with **10 passed tests**.

## 7\. Trade-offs and Scalability

Deterministic regular-expression rules provide explainability and predictable execution but cannot reliably identify every context-dependent or semantically subtle violation. Synchronous processing and SQLite simplify deployment but may become bottlenecks at higher workloads.

A production-scale architecture could introduce a durable message broker, stateless audit workers, managed database storage, partitioning, batch processing, and centralized monitoring. Further load testing is required before claiming support for 100,000 daily calls.

## 8\. AI Assistance Audit Log

**Tool used:** ChatGPT for development guidance, debugging assistance, test design, and documentation support.

**Flawed suggestion and correction:** An initial credential-detection regex did not recognize the phrase "Please share your OTP." A test exposed the missed detection. The pattern was updated to recognize sharing requests involving OTPs and verification codes, and the engine tests were rerun.

All implementation and benchmark claims should be verified against the submitted repository and execution environment.

**Benchmark Environment:** Intel Core i7-1355U (13th Gen), 15.55 GB RAM, Windows 11 Home (10.0.26300), Python 3.11.9, Docker Compose, and SQLite with WAL enabled.

The benchmark was conducted locally using concurrent HTTP clients. Results represent prototype performance on this machine and should not be interpreted as production-scale capacity.
