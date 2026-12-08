import os

import httpx

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_MODEL = "gemini-3.5-flash-lite"


class ProviderError(Exception):
    """The LLM provider failed, timed out, or returned an unusable response."""


class GeminiClient:
    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, timeout: float = 30.0):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def complete(self, prompt: str) -> str:
        # Returns the model's raw text; the caller validates it against the schema.
        try:
            resp = httpx.post(
                GEMINI_URL.format(model=self.model),
                headers={"x-goog-api-key": self.api_key},  # header, so the key never appears in URLs or logs
                json={
                    "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json"},
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        except (httpx.HTTPError, ValueError, KeyError, IndexError) as e:
            raise ProviderError(type(e).__name__) from e


def get_client() -> GeminiClient | None:
    # No key means no LLM: the endpoint falls back to its offline stub.
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    return GeminiClient(api_key, model=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL))
