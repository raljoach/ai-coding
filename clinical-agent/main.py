import json
import time
from typing import Annotated

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, StringConstraints

app = FastAPI(title="clinical-agent")


class DraftRequest(BaseModel):
    # Rejects "" and whitespace-only notes with a 422.
    encounter_notes: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Section(BaseModel):
    title: str
    content: str


class DraftResponse(BaseModel):
    summary: str
    sections: list[Section]
    warnings: list[str]


def lookup_guideline(encounter_notes: str) -> str:
    # Stub tool: will query a clinical guideline source.
    return "Stub guideline: follow standard of care."


def call_with_retry(fn, *args, attempts: int = 3, base_delay: float = 0.5):
    # Retries fn with exponential backoff (0.5s, 1s, ...); re-raises on the last failure.
    for attempt in range(attempts):
        try:
            return fn(*args)
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(base_delay * 2**attempt)


def stream_json(draft: DraftResponse):
    # Streams one JSON object piece by piece: summary, then each section, then warnings.
    yield '{"summary":' + json.dumps(draft.summary) + ',"sections":['
    for i, section in enumerate(draft.sections):
        yield ("," if i else "") + section.model_dump_json()
    yield '],"warnings":' + json.dumps(draft.warnings) + "}"


@app.post("/draft", responses={200: {"model": DraftResponse}})
def draft(req: DraftRequest) -> StreamingResponse:
    # Tool call runs before streaming starts, so a failure still returns a 500.
    guideline = call_with_retry(lookup_guideline, req.encounter_notes)
    # Stub: hardcoded output until the drafting model is wired in.
    result = DraftResponse(
        summary="Stub summary of the encounter.",
        sections=[
            Section(title="Subjective", content="Stub subjective findings."),
            Section(title="Objective", content="Stub objective findings."),
            Section(title="Assessment", content="Stub assessment."),
            Section(title="Plan", content=f"Stub plan. {guideline}"),
        ],
        warnings=["Stub output: not generated from encounter_notes."],
    )
    return StreamingResponse(stream_json(result), media_type="application/json")
