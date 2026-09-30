from fastapi import HTTPException
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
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
        return HTTPException(
            status_code=503,
            detail="OpenAI rejected the request: rate limit reached or no credits remaining.",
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
