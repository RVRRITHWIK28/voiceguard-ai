from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    speaker: Literal["agent", "customer", "system"]
    text: str = Field(min_length=1, max_length=12000)

class CallInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    call_id: str = Field(min_length=1, max_length=128)
    agent_id: str = Field(min_length=1, max_length=128)
    turns: list[Turn] = Field(min_length=1, max_length=300)
    required_disclosures: list[str] = Field(default_factory=list, max_length=20)

class Finding(BaseModel):
    rule_id: str
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    description: str
    turn_index: int | None = None
    evidence: str | None = None

class AuditResult(BaseModel):
    call_id: str
    agent_id: str
    status: Literal["pass", "review", "fail"]
    risk_score: int = Field(ge=0, le=100)
    finding_count: int = Field(ge=0)
    findings: list[Finding]
    policy_version: str
