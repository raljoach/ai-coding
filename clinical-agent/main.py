import json
import time
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, StringConstraints, ValidationError

from llm_client import ProviderError, get_client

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


FALLBACK = DraftResponse(
    summary="",
    sections=[],
    warnings=["Draft could not be generated in the expected format; write this note manually."],
)


def stub_draft(guideline: str) -> DraftResponse:
    # Offline stub used when no GEMINI_API_KEY is set.
    return DraftResponse(
        summary="Stub summary of the encounter.",
        sections=[
            Section(title="Subjective", content="Stub subjective findings."),
            Section(title="Objective", content="Stub objective findings."),
            Section(title="Assessment", content="Stub assessment."),
            Section(title="Plan", content=f"Stub plan. {guideline}"),
        ],
        warnings=["Stub output: not generated from encounter_notes."],
    )


def build_prompt(encounter_notes: str, guideline: str) -> str:
    return (
        "Draft clinical documentation from these encounter notes. Reply with JSON only, "
        f"matching this JSON schema:\n{json.dumps(DraftResponse.model_json_schema())}\n\n"
        f"Relevant guideline:\n{guideline}\n\nEncounter notes:\n{encounter_notes}"
    )


def generate_draft(llm, encounter_notes: str, guideline: str) -> DraftResponse:
    # Call -> validate -> one repair retry with the error -> fallback. ProviderError propagates.
    prompt = build_prompt(encounter_notes, guideline)
    raw = llm.complete(prompt)
    try:
        return DraftResponse.model_validate_json(raw)
    except ValidationError as e:
        repair_prompt = (
            f"{prompt}\n\nYour previous reply:\n{raw}\n\n"
            f"It failed schema validation:\n{e}\n\nReply with corrected JSON only."
        )
    try:
        return DraftResponse.model_validate_json(llm.complete(repair_prompt))
    except ValidationError:
        return FALLBACK


def stream_json(draft: DraftResponse):
    # Streams one JSON object piece by piece: summary, then each section, then warnings.
    yield '{"summary":' + json.dumps(draft.summary) + ',"sections":['
    for i, section in enumerate(draft.sections):
        yield ("," if i else "") + section.model_dump_json()
    yield '],"warnings":' + json.dumps(draft.warnings) + "}"


@app.post("/draft", responses={200: {"model": DraftResponse}})
def draft(req: DraftRequest) -> StreamingResponse:
    # Tool and LLM calls run before streaming starts, so failures still return clean errors.
    guideline = call_with_retry(lookup_guideline, req.encounter_notes)
    llm = get_client()
    if llm is None:
        result = stub_draft(guideline)
    else:
        try:
            result = generate_draft(llm, req.encounter_notes, guideline)
        except ProviderError:
            raise HTTPException(status_code=503, detail="LLM provider unavailable") from None
    return StreamingResponse(stream_json(result), media_type="application/json")
