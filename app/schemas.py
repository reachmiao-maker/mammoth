from typing import Any, Optional
from pydantic import BaseModel


class Clause(BaseModel):
    section_number: str
    title: str
    text: str
    location_index: int


class RuleIssue(BaseModel):
    clause_category: str
    clause_ref: str
    quote: str
    policy: str
    status: str
    risk: str
    fallback: str
    escalate: bool
    explanation: str


class ReviewResponse(BaseModel):
    counterparty: Optional[str] = None
    nda_date: Optional[str] = None
    governing_law: Optional[str] = None
    overall_risk: str
    escalation_required: bool
    issue_count: int
    high_risk_count: int
    issues: list[RuleIssue]
    memo: dict[str, Any]
    review_id: int
