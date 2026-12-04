from src.models import CallInput, Turn
from src.core.engine import audit_call

def test_detects_credential_request():
    call = CallInput(call_id="c1", agent_id="a1",
        turns=[Turn(speaker="agent", text="Please tell me your OTP.")])
    result = audit_call(call)
    assert result.status == "fail"
    assert any(f.rule_id == "CREDENTIAL_REQUEST" for f in result.findings)

def test_clean_call_passes():
    call = CallInput(call_id="c2", agent_id="a1",
        turns=[Turn(speaker="agent", text="I can explain the available options.")])
    result = audit_call(call)
    assert result.status == "pass" and result.finding_count == 0

def test_missing_disclosure_is_review():
    call = CallInput(call_id="c3", agent_id="a1",
        turns=[Turn(speaker="agent", text="How may I help?")],
        required_disclosures=["This call may be recorded"])
    result = audit_call(call)
    assert result.status == "review"
    assert result.findings[0].rule_id == "MISSING_REQUIRED_DISCLOSURE"
