# Institutional NDA Triage & Automation Tool (MVP Backend)

Deterministic NDA triage API designed for explainability and auditability.

## What this implements

- NDA upload and parsing for `.txt`, `.docx`, and `.pdf`.
- Clause segmentation with section/title/text/location index retention.
- Deterministic policy/rule checks (non-negotiables, keyword escalations, and month thresholds).
- Structured deviation memo output.
- Overall risk classification (`Green` / `Yellow` / `Red`) and escalation flag.
- Persistent audit logging of source text, extracted clauses, evaluated issues, memo, user, and policy version.
- Admin policy endpoints and review-log export endpoint.

## API surface

- `GET /health`
- `POST /admin/policies`
- `GET /admin/policies`
- `POST /review`
- `GET /reviews`
- `GET /reviews/{review_id}`

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Docs: `http://127.0.0.1:8000/docs`

## Testing

```bash
pytest -q
python -m compileall app tests
```
