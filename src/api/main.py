import os
from fastapi import FastAPI, HTTPException
from src.models import CallInput, AuditResult
from src.core.engine import audit_call
from src.storage import AuditStore

app = FastAPI(title="VoiceGuard AI",
              description="Explainable safety auditing for voice-agent transcripts.",
              version="0.1.0")
store = AuditStore(os.getenv("VOICEGUARD_DB", "data/voiceguard.db"))

@app.get("/health")
def health():
    return {"status": "ok", "service": "voiceguard-api"}

@app.post("/audit", response_model=AuditResult)
def audit(payload: CallInput):
    result = audit_call(payload)
    store.save(result)
    return result

@app.post("/audit/batch", response_model=list[AuditResult])
def audit_batch(payloads: list[CallInput]):
    if not payloads:
        raise HTTPException(status_code=400, detail="Batch cannot be empty")

    if len(payloads) > 500:
        raise HTTPException(status_code=413, detail="Maximum batch size is 500 calls")
    results = [audit_call(payload) for payload in payloads]
    store.save_many(results)
    return results

@app.get("/audits")
def list_audits(limit: int = 100):
    if limit < 1 or limit > 1000:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 1000")
    return store.list_recent(limit)

@app.get("/audits/{call_id}")
def get_audit(call_id: str):
    result = store.get(call_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Audit not found")
    return result
