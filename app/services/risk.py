from app.schemas import RuleIssue


def classify_overall_risk(issues: list[RuleIssue]) -> tuple[str, bool, int, int]:
    if not issues:
        return "Green", False, 0, 0
    has_red = any(i.risk == "Red" for i in issues)
    has_yellow = any(i.risk == "Yellow" for i in issues)
    escalation = any(i.escalate for i in issues)
    high_risk_count = sum(1 for i in issues if i.risk == "Red")

    if has_red:
        return "Red", escalation, len(issues), high_risk_count
    if has_yellow:
        return "Yellow", escalation, len(issues), high_risk_count
    return "Green", escalation, len(issues), high_risk_count
