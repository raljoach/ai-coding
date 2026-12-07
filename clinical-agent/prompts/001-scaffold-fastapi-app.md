## Prompt

Scaffold a FastAPI app in a new folder clinical-agent: one POST /draft endpoint accepting {encounter_notes: str} and returning structured JSON {summary: str, sections: [...], warnings: [...]} with a hardcoded stub implementation. Add a README with one line on the problem and the Jan 1 milestones. Keep it to the scaffold + endpoint + README — no extra files.
What it should produce: a runnable app + README. Verify before committing: uvicorn starts, a curl POST returns 200 with the exact JSON shape, and you can explain every line of the diff. Small diff, you review it, you write the commit message.

## Result

Commit `999332b`: Add clinical-agent FastAPI scaffold with stub /draft endpoint
