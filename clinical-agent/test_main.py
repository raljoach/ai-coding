from fastapi.testclient import TestClient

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
