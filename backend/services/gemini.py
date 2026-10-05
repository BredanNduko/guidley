"""Google Gemini provider.

Gemini is used for answer generation. It has no text-embedding endpoint that
matches the OpenAI shape, so embeddings keep using the local hashed vectors
unless a separate embedding provider is configured.
"""

import json
import os
import time
import urllib.error
import urllib.request

from dotenv import load_dotenv

load_dotenv()

API_BASE = (
    "https://generativelanguage.googleapis.com/v1beta"
)

DEFAULT_MODEL = "gemini-3.5-flash"

RETRYABLE_STATUS = (429, 500, 502, 503, 504)


class GeminiError(RuntimeError):
    def __init__(
        self,
        message: str,
        status: int | None = None,
        body: str = "",
    ):
        super().__init__(message)

        self.status = status
        self.body = body


class GeminiUnavailable(GeminiError):
    """Transient capacity or rate limit, safe to retry."""


def _build_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")

    if not key:
        return None

    if "your_" in key:
        return None

    return key


api_key = _build_key()

MAX_ATTEMPTS = 4


def is_configured() -> bool:
    return api_key is not None


def _post(
    model: str,
    payload: dict,
) -> dict:
    if api_key is None:
        raise GeminiError(
            "GEMINI_API_KEY is not configured. "
            "Add it to your .env file to enable Gemini answers."
        )

    request = urllib.request.Request(
        f"{API_BASE}/models/{model}:generateContent?key={api_key}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    last_error: Exception | None = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(
                request,
                timeout=60,
            ) as response:
                return json.loads(response.read())

        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", "replace")

            last_error = GeminiError(
                f"Gemini returned {error.code}",
                status=error.code,
                body=body,
            )

            if (
                error.code in RETRYABLE_STATUS
                and attempt < MAX_ATTEMPTS
            ):
                time.sleep(2 * attempt)
                continue

            raise last_error from error

        except urllib.error.URLError as error:
            last_error = GeminiError(
                f"Could not reach Gemini: {error.reason}"
            )

            if attempt < MAX_ATTEMPTS:
                time.sleep(2 * attempt)
                continue

            raise last_error from error

    raise last_error or GeminiError("Gemini request failed")


def generate_answer(
    question: str,
    chunks: list[dict],
) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not chunks:
        return "I could not find relevant information in the available documents."

    model = os.getenv(
        "GEMINI_MODEL",
        DEFAULT_MODEL,
    )

    context = "\n\n".join(
        f"Source: {chunk['metadata']['filename']}\n"
        f"{chunk['metadata']['text']}"
        for chunk in chunks
    )

    prompt = (
        "You are Guidely, an internal knowledge assistant.\n\n"
        "Answer the question using only the document context below. "
        "If the context does not contain the answer, say so plainly. "
        "Keep the answer concise.\n\n"
        f"Question:\n{question}\n\n"
        f"Document context:\n{context}"
    )

    result = _post(
        model,
        {
            "contents": [
                {"parts": [{"text": prompt}]}
            ],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 800,
            },
        },
    )

    try:
        return (
            result["candidates"][0]["content"]["parts"][0]["text"]
            .strip()
        )
    except (KeyError, IndexError, TypeError) as error:
        raise GeminiError(
            "Unexpected response shape from Gemini",
            body=json.dumps(result)[:400],
        ) from error
