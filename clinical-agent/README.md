# clinical-agent

Clinicians spend too much time turning raw encounter notes into structured documentation; this service drafts that documentation for them to review.

## Milestones (by Jan 1)

- [x] Scaffold: `POST /draft` returns the target JSON shape (stub).
- [ ] Replace the stub with LLM-generated drafts from `encounter_notes`.
- [ ] Emit real warnings (missing info, uncertain or unsupported claims).
- [ ] Evaluate on a small set of sample encounters.

## Run

```sh
pip install -r requirements.txt
uvicorn main:app --reload
curl -X POST localhost:8000/draft -H 'Content-Type: application/json' -d '{"encounter_notes": "..."}'
```
