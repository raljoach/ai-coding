import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_draft_returns_structured_json():
    note = "45yo M, 3 days productive cough, T 38.1C, clear lungs. No allergies."
    resp = client.post("/draft", json={"encounter_notes": note})

    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"summary", "sections", "warnings"}
    assert isinstance(body["summary"], str)
    assert body["sections"] and all(set(s) == {"title", "content"} for s in body["sections"])
    assert all(isinstance(w, str) for w in body["warnings"])


@pytest.mark.parametrize("payload", [{"encounter_notes": ""}, {"encounter_notes": "   "}, {}])
def test_draft_rejects_empty_whitespace_or_missing_notes(payload):
    assert client.post("/draft", json=payload).status_code == 422


def test_draft_retries_flaky_guideline_lookup(monkeypatch):
    calls = []

    def flaky_lookup(encounter_notes):
        calls.append(encounter_notes)
        if len(calls) == 1:
            raise RuntimeError("transient failure")
        return "Stub guideline."

    monkeypatch.setattr(main, "lookup_guideline", flaky_lookup)
    monkeypatch.setattr(main.time, "sleep", lambda seconds: None)  # skip backoff wait

    resp = client.post("/draft", json={"encounter_notes": "Synthetic note: cough x3d."})

    assert resp.status_code == 200
    assert len(calls) == 2
