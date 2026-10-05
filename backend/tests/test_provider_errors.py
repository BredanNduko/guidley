import pytest
from openai import (
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
)

from services.provider_errors import provider_error


class FakeResponse:
    status_code = 429
    request = object()
    headers = {}


def test_insufficient_quota_is_reported_as_billing():
    error = RateLimitError(
        "rate limited",
        response=FakeResponse(),
        body={
            "error": {
                "code": "credit_balance_exhausted",
                "message": "You have no credits remaining.",
            }
        },
    )

    result = provider_error(error)

    assert result.status_code == 503
    assert "no credits" in result.detail


def test_plain_rate_limit_is_reported_as_rate_limit():
    error = RateLimitError(
        "rate limited",
        response=FakeResponse(),
        body=None,
    )

    result = provider_error(error)

    assert result.status_code == 503
    assert "rate limit" in result.detail.lower()


def test_authentication_error_maps_to_502():
    error = AuthenticationError(
        "bad key",
        response=FakeResponse(),
        body=None,
    )

    result = provider_error(error)

    assert result.status_code == 502
    assert "rejected" in result.detail


def test_connection_error_maps_to_503():
    error = APIConnectionError(request=object())

    result = provider_error(error)

    assert result.status_code == 503
    assert "reach OpenAI" in result.detail


def test_unknown_error_is_reraised():
    with pytest.raises(ValueError):
        provider_error(ValueError("boom"))
