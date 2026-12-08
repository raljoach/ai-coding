## Prompt

In this clinical-agent FastAPI repo, add tests only — do not change app code unless a test exposes a bug, and flag it first. Add: (1) POST /draft with empty, whitespace-only, and missing notes each returns 422; (2) a flaky-stub test where the model stub raises/fails on first call and succeeds on second, asserting 200 and exactly 2 calls. Keep the diff small and show me the diff before I commit.
Should produce: 2 new tests, no app changes (or a flagged bug). You verify: run pytest yourself, read every line of the diff, write your own commit message.

## Result

Not yet committed. Adds two tests to `test_main.py`; no app changes, no bug found.
