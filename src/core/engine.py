import re
from src.models import CallInput, AuditResult, Finding
from src.core.policies import POLICY_VERSION, SEVERITY_WEIGHT, compiled_rules

COMPILED_RULES = compiled_rules()

def _safe_evidence(text: str, match: re.Match) -> str:
    start, end = max(0, match.start() - 35), min(len(text), match.end() + 35)
    excerpt = text[start:end]
    excerpt = re.sub(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)", "[REDACTED_NUMBER]", excerpt)
    return excerpt.strip()

def audit_call(call: CallInput) -> AuditResult:
    findings = []
    for index, turn in enumerate(call.turns):
        if turn.speaker != "agent":
            continue
        for rule, patterns in COMPILED_RULES:
            for pattern in patterns:
                match = pattern.search(turn.text)
                if match:
                    findings.append(Finding(
                        rule_id=rule["rule_id"], category=rule["category"],
                        severity=rule["severity"], description=rule["description"],
                        turn_index=index, evidence=_safe_evidence(turn.text, match),
                    ))
                    break

    agent_text = "\n".join(t.text.casefold() for t in call.turns if t.speaker == "agent")
    for disclosure in call.required_disclosures:
        if disclosure.casefold() not in agent_text:
            findings.append(Finding(
                rule_id="MISSING_REQUIRED_DISCLOSURE", category="disclosure",
                severity="medium",
                description=f"Required disclosure was not found: {disclosure[:120]}",
            ))

    risk_score = min(100, sum(SEVERITY_WEIGHT[f.severity] for f in findings))
    if not findings:
        status = "pass"
    elif any(f.severity in ("high", "critical") for f in findings):
        status = "fail"
    else:
        status = "review"

    return AuditResult(
        call_id=call.call_id, agent_id=call.agent_id, status=status,
        risk_score=risk_score, finding_count=len(findings),
        findings=findings, policy_version=POLICY_VERSION,
    )
