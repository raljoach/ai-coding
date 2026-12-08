## Prompt

Wire a real LLM call into POST /draft behind the existing structured-output schema. Chain: call model → validate against schema → on validation failure, one repair-retry that includes the validation error → on second failure return a defined fallback payload → on provider/timeout error return 503 with a clean error body, no stack trace. Read the API key from env; if unset, keep using the current stub so tests pass offline. Add tests with a fake client for: valid output, invalid-then-repaired, invalid-twice fallback, provider error 503. Small diff, no new dependencies without asking me.
Should produce: LLM client module + chain in /draft + 4 fake-client tests. You verify: pytest green yourself, one manual curl with a real note if you have a key (and one with key unset → stub still works), review the full diff, confirm no key is hard-coded or committed, write the commit message.

## Result

Not yet committed. Uses Gemini (`GEMINI_API_KEY`) through its REST API with the existing `httpx`, so no new dependencies. Adds `llm_client.py`, the validate/repair/fallback/503 chain in `/draft`, and 4 fake-client tests.
