from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db


def test_end_to_end_review_flow():
    init_db()
    client = TestClient(app)

    policy_payload = {
        "clause_category": "Residuals",
        "policy": "Not permitted",
        "non_negotiable": True,
        "threshold_months_yellow": None,
        "threshold_months_red": None,
        "escalate_if_present": True,
        "risk_level": "High",
        "fallback_language": "Delete residuals provision in its entirety.",
        "keyword": "residual",
        "policy_version": "v1",
    }
    create_policy = client.post("/admin/policies", json=policy_payload)
    assert create_policy.status_code == 200

    nda_text = (
        "1 Confidentiality\n"
        "Recipient may retain residual knowledge from disclosures for 48 months.\n\n"
        "2 Governing Law\n"
        "This agreement is governed by New York law."
    )

    files = {"file": ("nda.txt", nda_text.encode("utf-8"), "text/plain")}
    data = {"user_id": "tester", "counterparty": "Acme", "nda_date": "2026-01-01", "governing_law": "US"}
    review = client.post("/review", files=files, data=data)

    assert review.status_code == 200
    body = review.json()
    assert body["overall_risk"] == "Red"
    assert body["escalation_required"] is True
    assert body["issue_count"] >= 1
    assert body["memo"]["header"]["counterparty"] == "Acme"
