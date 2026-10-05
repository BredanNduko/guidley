from fastapi import HTTPException
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from services import gemini


def gemini_error(error: Exception) -> HTTPException:
    """Map a Gemini failure to a useful HTTP response."""
    if isinstance(error, gemini.GeminiUnavailable):
        return HTTPException(
            status_code=503,
            detail=(
                "Gemini is busy right now. Please try again in a moment."
            ),
        )

    status = getattr(error, "status", None)

    if status == 429:
        return HTTPException(
            status_code=503,
            detail="Gemini rate limit reached. Please try again shortly.",
        )

    if status in (401, 403):
        return HTTPException(
            status_code=502,
            detail=(
                "GEMINI_API_KEY was rejected. "
                "Check the key in your .env file."
            ),
        )

    return HTTPException(
        status_code=502,
        detail=f"Gemini returned an error ({status}).",
    )


def provider_error(error: Exception) -> HTTPException:
    """Map an OpenAI provider failure to a useful HTTP response.

    Billing and auth problems are the common cases in local development, and
    the raw SDK exception is unhelpful to a browser user.
    """
    if isinstance(error, AuthenticationError):
        return HTTPException(
            status_code=502,
            detail="OPENAI_API_KEY was rejected. Check the key in your .env file.",
        )

    if isinstance(error, RateLimitError):
        body = str(error.body or "")

        if "insufficient_quota" in body or "credit_balance_exhausted" in body:
            return HTTPException(
                status_code=503,
                detail=(
                    "OpenAI account has no credits remaining. "
                    "Add credits at "
                    "https://platform.openai.com/settings/organization/billing/."
                ),
            )

        return HTTPException(
            status_code=503,
            detail="OpenAI rate limit reached. Please wait a moment and retry.",
        )

    if isinstance(error, APIConnectionError):
        return HTTPException(
            status_code=503,
            detail="Could not reach OpenAI. Check your network connection.",
        )

    if isinstance(error, APIStatusError):
        return HTTPException(
            status_code=502,
            detail=f"OpenAI returned an error ({error.status_code}).",
        )

    if isinstance(error, OpenAI):
        return HTTPException(
            status_code=502,
            detail="Unexpected error from OpenAI.",
        )

    raise error
