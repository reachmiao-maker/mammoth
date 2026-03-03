import re
from app.models import PolicyRule
from app.schemas import Clause, RuleIssue


def _extract_months(text: str) -> int | None:
    match = re.search(r"(\d{1,2})\s*(?:month|months)", text.lower())
    return int(match.group(1)) if match else None


def evaluate_rules(clauses: list[Clause], rules: list[PolicyRule]) -> list[RuleIssue]:
    issues: list[RuleIssue] = []

    for clause in clauses:
        clause_text_lower = clause.text.lower()
        for rule in rules:
            keyword_hit = bool(rule.keyword and rule.keyword.lower() in clause_text_lower)
            months = _extract_months(clause.text)

            status = None
            risk = None
            escalate = False
            explanation = None

            if rule.non_negotiable and keyword_hit:
                status = "Violation"
                risk = "Red"
                escalate = True
                explanation = "Non-negotiable prohibited term detected."
            elif months is not None and rule.threshold_months_red is not None and months > rule.threshold_months_red:
                status = "Threshold Breach"
                risk = "Red"
                escalate = True
                explanation = f"Term length {months} months exceeds red threshold {rule.threshold_months_red}."
            elif months is not None and rule.threshold_months_yellow is not None and months > rule.threshold_months_yellow:
                status = "Threshold Breach"
                risk = "Yellow"
                escalate = rule.escalate_if_present
                explanation = f"Term length {months} months exceeds yellow threshold {rule.threshold_months_yellow}."
            elif keyword_hit and rule.escalate_if_present:
                status = "Flagged"
                risk = "Yellow"
                escalate = True
                explanation = "Configured escalation keyword detected."

            if status and explanation and risk:
                issues.append(
                    RuleIssue(
                        clause_category=rule.clause_category,
                        clause_ref=f"{clause.section_number} {clause.title}",
                        quote=clause.text[:300],
                        policy=rule.policy,
                        status=status,
                        risk=risk,
                        fallback=rule.fallback_language,
                        escalate=escalate,
                        explanation=explanation,
                    )
                )

    return issues
