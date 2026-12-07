from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="clinical-agent")


class DraftRequest(BaseModel):
    encounter_notes: str


class Section(BaseModel):
    title: str
    content: str


class DraftResponse(BaseModel):
    summary: str
    sections: list[Section]
    warnings: list[str]


@app.post("/draft", response_model=DraftResponse)
def draft(req: DraftRequest) -> DraftResponse:
    # Stub: hardcoded output until the drafting model is wired in.
    return DraftResponse(
        summary="Stub summary of the encounter.",
        sections=[
            Section(title="Subjective", content="Stub subjective findings."),
            Section(title="Objective", content="Stub objective findings."),
            Section(title="Assessment", content="Stub assessment."),
            Section(title="Plan", content="Stub plan."),
        ],
        warnings=["Stub output: not generated from encounter_notes."],
    )
