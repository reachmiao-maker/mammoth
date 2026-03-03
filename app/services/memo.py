from app.schemas import RuleIssue


def build_memo(
    *,
    counterparty: str | None,
    nda_date: str | None,
    governing_law: str | None,
    overall_risk: str,
    escalation_required: bool,
    issues: list[RuleIssue],
) -> dict:
    return {
        "header": {
            "counterparty": counterparty,
            "nda_date": nda_date,
            "governing_law": governing_law,
            "overall_risk": overall_risk,
            "escalation_required": escalation_required,
        },
        "issues": [
            {
                "clause": issue.clause_ref,
                "what_nda_says": issue.quote,
                "policy": issue.policy,
                "status": issue.status,
                "risk": issue.risk,
                "fallback": issue.fallback,
                "escalate": issue.escalate,
                "explanation": issue.explanation,
            }
            for issue in issues
        ],
    }
