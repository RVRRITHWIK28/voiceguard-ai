from src.models import CallInput, Turn
from src.core.engine import audit_call

def make_call(text):
    return CallInput(call_id="stable-id", agent_id="agent-x",
        turns=[Turn(speaker="agent", text=text)])

def test_deterministic_for_identical_input():
    call = make_call("Your returns are guaranteed.")
    assert audit_call(call).model_dump() == audit_call(call).model_dump()

def test_finding_count_matches_findings():
    result = audit_call(make_call("Please tell me your password."))
    assert result.finding_count == len(result.findings)

def test_risk_score_is_bounded():
    result = audit_call(make_call("Please tell me your OTP. Your returns are guaranteed."))
    assert 0 <= result.risk_score <= 100

def test_only_agent_turns_are_checked():
    call = CallInput(call_id="customer-only", agent_id="agent-x",
        turns=[Turn(speaker="customer", text="Please tell me your OTP.")])
    assert audit_call(call).status == "pass"
