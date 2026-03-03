import json
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from sqlmodel import Session, select

from app.database import get_session, init_db
from app.models import PolicyRule, ReviewAudit
from app.schemas import ReviewResponse, RuleIssue
from app.services.memo import build_memo
from app.services.parser import extract_text_from_bytes, segment_clauses
from app.services.risk import classify_overall_risk
from app.services.rules import evaluate_rules

app = FastAPI(title="Institutional NDA Triage API", version="0.2.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/admin/policies", response_model=PolicyRule)
def create_policy(rule: PolicyRule, session: Session = Depends(get_session)) -> PolicyRule:
    session.add(rule)
    session.commit()
    session.refresh(rule)
    return rule


@app.get("/admin/policies", response_model=list[PolicyRule])
def list_policies(session: Session = Depends(get_session)) -> list[PolicyRule]:
    return list(session.exec(select(PolicyRule)).all())


@app.post("/review", response_model=ReviewResponse)
async def review_nda(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    counterparty: str | None = Form(default=None),
    nda_date: str | None = Form(default=None),
    governing_law: str | None = Form(default=None),
    session: Session = Depends(get_session),
) -> ReviewResponse:
    payload = await file.read()
    try:
        text = extract_text_from_bytes(file.filename, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    clauses = segment_clauses(text)
    rules = list(session.exec(select(PolicyRule)).all())
    issues = evaluate_rules(clauses, rules)
    overall_risk, escalation_required, issue_count, high_risk_count = classify_overall_risk(issues)
    memo = build_memo(
        counterparty=counterparty,
        nda_date=nda_date,
        governing_law=governing_law,
        overall_risk=overall_risk,
        escalation_required=escalation_required,
        issues=issues,
    )

    policy_version = rules[0].policy_version if rules else "v1"
    audit = ReviewAudit(
        filename=file.filename,
        user_id=user_id,
        counterparty=counterparty,
        nda_date=nda_date,
        governing_law=governing_law,
        uploaded_text=text,
        clauses_json=json.dumps([c.model_dump() for c in clauses]),
        evaluation_json=json.dumps([i.model_dump() for i in issues]),
        memo_json=json.dumps(memo),
        overall_risk=overall_risk,
        escalation_required=escalation_required,
        policy_version=policy_version,
    )
    session.add(audit)
    session.commit()
    session.refresh(audit)

    return ReviewResponse(
        counterparty=counterparty,
        nda_date=nda_date,
        governing_law=governing_law,
        overall_risk=overall_risk,
        escalation_required=escalation_required,
        issue_count=issue_count,
        high_risk_count=high_risk_count,
        issues=issues,
        memo=memo,
        review_id=audit.id,
    )


@app.get("/reviews", response_model=list[dict])
def list_reviews(session: Session = Depends(get_session)) -> list[dict]:
    reviews = list(session.exec(select(ReviewAudit)).all())
    return [
        {
            "review_id": review.id,
            "filename": review.filename,
            "user_id": review.user_id,
            "overall_risk": review.overall_risk,
            "escalation_required": review.escalation_required,
            "created_at": review.created_at.isoformat(),
            "policy_version": review.policy_version,
            "model_version": review.model_version,
        }
        for review in reviews
    ]


@app.get("/reviews/{review_id}", response_model=ReviewResponse)
def get_review(review_id: int, session: Session = Depends(get_session)) -> ReviewResponse:
    review = session.get(ReviewAudit, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    issue_dicts = json.loads(review.evaluation_json)
    issues = [RuleIssue(**issue) for issue in issue_dicts]
    memo = json.loads(review.memo_json)
    return ReviewResponse(
        counterparty=review.counterparty,
        nda_date=review.nda_date,
        governing_law=review.governing_law,
        overall_risk=review.overall_risk,
        escalation_required=review.escalation_required,
        issue_count=len(issues),
        high_risk_count=sum(1 for issue in issues if issue.risk == "Red"),
        issues=issues,
        memo=memo,
        review_id=review.id,
    )
