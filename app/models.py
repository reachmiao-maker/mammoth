from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


class PolicyRule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    clause_category: str
    policy: str
    non_negotiable: bool = False
    threshold_months_yellow: Optional[int] = None
    threshold_months_red: Optional[int] = None
    escalate_if_present: bool = False
    risk_level: str = "Low"
    fallback_language: str
    keyword: Optional[str] = None
    policy_version: str = "v1"


class ReviewAudit(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    user_id: str
    counterparty: Optional[str] = None
    nda_date: Optional[str] = None
    governing_law: Optional[str] = None
    uploaded_text: str
    clauses_json: str
    evaluation_json: str
    memo_json: str
    overall_risk: str
    escalation_required: bool
    model_version: str = "llm-disabled-mvp"
    policy_version: str = "v1"
    created_at: datetime = Field(default_factory=datetime.utcnow)
