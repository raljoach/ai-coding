import json

import pytest
from fastapi.testclient import TestClient

import main
from llm_client import ProviderError
from main import app

client = TestClient(app)

NOTE = {"encounter_notes": "Synthetic note: 45yo M, cough x3d, afebrile."}
VALID = {
    "summary": "45yo M with 3 days of cough.",
    "sections": [{"title": "Assessment", "content": "Likely viral URI."}],
    "warnings": [],
}


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    # Tests never call the real provider, even if GEMINI_API_KEY is set locally.
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


class FakeLLM:
    """Returns (or raises) the given outputs in order and records each prompt."""

    def __init__(self, *outputs):
        self.outputs = list(outputs)
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def use_fake(monkeypatch, *outputs):
    fake = FakeLLM(*outputs)
    monkeypatch.setattr(main, "get_client", lambda: fake)
    return fake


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


def test_llm_valid_output(monkeypatch):
    fake = use_fake(monkeypatch, json.dumps(VALID))
    resp = client.post("/draft", json=NOTE)
    assert resp.status_code == 200
    assert resp.json() == VALID
    assert len(fake.prompts) == 1


def test_llm_invalid_then_repaired(monkeypatch):
    fake = use_fake(monkeypatch, '{"summary": "missing fields"}', json.dumps(VALID))
    resp = client.post("/draft", json=NOTE)
    assert resp.status_code == 200
    assert resp.json() == VALID
    assert len(fake.prompts) == 2
    assert "failed schema validation" in fake.prompts[1] and "sections" in fake.prompts[1]


def test_llm_invalid_twice_returns_fallback(monkeypatch):
    fake = use_fake(monkeypatch, "not json", "still not json")
    resp = client.post("/draft", json=NOTE)
    assert resp.status_code == 200
    assert resp.json() == main.FALLBACK.model_dump()
    assert len(fake.prompts) == 2


def test_llm_provider_error_returns_503(monkeypatch):
    use_fake(monkeypatch, ProviderError("ReadTimeout"))
    resp = client.post("/draft", json=NOTE)
    assert resp.status_code == 503
    assert resp.json() == {"detail": "LLM provider unavailable"}
