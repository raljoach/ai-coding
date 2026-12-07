## Prompt

To the /draft endpoint add: (1) one tool call — a stub lookup_guideline() function the endpoint calls before drafting; (2) streaming response; (3) retry with backoff on the tool call; (4) Pydantic validation rejecting empty notes with 422. Add one pytest posting a synthetic encounter note and asserting 200 + response shape.
What it should produce: only the endpoint/tool/test diff. Verify before committing: run the test yourself and watch it pass, confirm the endpoint actually returns (not just starts), and check the diff is small enough to explain line by line. You run tests/evals, you write commit messages.

## Result

Commit `39fdbc1`: Add guideline tool call, retry, streaming, and validation to /draft
