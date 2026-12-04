from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_audit_endpoint():
    response = client.post("/audit", json={
        "call_id": "api-test-1", "agent_id": "agent-1",
        "turns": [{"speaker": "agent", "text": "Please tell me your OTP."}],
        "required_disclosures": []
    })
    assert response.status_code == 200
    assert response.json()["status"] == "fail"

def test_rejects_unknown_fields():
    response = client.post("/audit", json={
        "call_id": "bad-1", "agent_id": "agent-1",
        "turns": [{"speaker": "agent", "text": "Hello"}],
        "unexpected": True
    })
    assert response.status_code == 422
