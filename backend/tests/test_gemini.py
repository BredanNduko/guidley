import json
import urllib.error

import pytest

from services import gemini
from services.provider_errors import gemini_error


def test_unconfigured_without_key(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "api_key",
        None,
    )

    assert gemini.is_configured() is False

    with pytest.raises(gemini.GeminiError):
        gemini.generate_answer(
            "Question?",
            [
                {
                    "metadata": {
                        "filename": "policy.txt",
                        "text": "Leave is 21 days.",
                    }
                }
            ],
        )


def test_placeholder_key_is_ignored(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "your_api_key_here",
    )

    assert gemini._build_key() is None


def test_real_key_is_accepted(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "AQ.test-key-value",
    )

    assert gemini._build_key() == "AQ.test-key-value"


def test_generate_answer_without_chunks():
    answer = gemini.generate_answer(
        "Question?",
        [],
    )

    assert "could not find" in answer.lower()


def test_generate_answer_parses_response(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "api_key",
        "AQ.test",
    )

    def fake_post(model, payload):
        assert "Leave is 21 days." in json.dumps(payload)
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": "  21 days of leave.  "}
                        ]
                    }
                }
            ]
        }

    monkeypatch.setattr(
        gemini,
        "_post",
        fake_post,
    )

    result = gemini.generate_answer(
        "How much leave?",
        [
            {
                "metadata": {
                    "filename": "policy.txt",
                    "text": "Leave is 21 days.",
                }
            }
        ],
    )

    assert result == "21 days of leave."


def test_generate_answer_rejects_unexpected_shape(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "api_key",
        "AQ.test",
    )
    monkeypatch.setattr(
        gemini,
        "_post",
        lambda model, payload: {"unexpected": True},
    )

    with pytest.raises(gemini.GeminiError):
        gemini.generate_answer(
            "Question?",
            [
                {
                    "metadata": {
                        "filename": "policy.txt",
                        "text": "Text.",
                    }
                }
            ],
        )


def test_retry_then_success(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "api_key",
        "AQ.test",
    )
    monkeypatch.setattr(
        gemini,
        "MAX_ATTEMPTS",
        3,
    )
    monkeypatch.setattr(
        gemini.time,
        "sleep",
        lambda seconds: None,
    )

    attempts = {"count": 0}

    class FakeError(urllib.error.HTTPError):
        pass

    def fake_urlopen(request, timeout=None):
        attempts["count"] += 1

        if attempts["count"] < 3:
            raise FakeError(
                "http://x",
                503,
                "busy",
                {},
                None,
            )

        class FakeResponse:
            def read(self):
                return json.dumps(
                    {
                        "candidates": [
                            {
                                "content": {
                                    "parts": [{"text": "ok"}]
                                }
                            }
                        ]
                    }
                ).encode()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        return FakeResponse()

    monkeypatch.setattr(
        gemini.urllib.request,
        "urlopen",
        fake_urlopen,
    )

    result = gemini._post(
        "gemini-3.5-flash",
        {},
    )

    assert attempts["count"] == 3
    assert result["candidates"][0]["content"]["parts"][0]["text"] == "ok"


def test_non_retryable_raises_immediately(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "api_key",
        "AQ.test",
    )
    monkeypatch.setattr(
        gemini,
        "MAX_ATTEMPTS",
        4,
    )

    attempts = {"count": 0}

    class FakeError(urllib.error.HTTPError):
        pass

    def fake_urlopen(request, timeout=None):
        attempts["count"] += 1

        raise FakeError(
            "http://x",
            403,
            "forbidden",
            {},
            None,
        )

    monkeypatch.setattr(
        gemini.urllib.request,
        "urlopen",
        fake_urlopen,
    )

    with pytest.raises(gemini.GeminiError):
        gemini._post("gemini-3.5-flash", {})

    assert attempts["count"] == 1


def test_gemini_error_maps_rate_limit():
    error = gemini.GeminiError(
        "busy",
        status=429,
    )

    result = gemini_error(error)

    assert result.status_code == 503
    assert "rate limit" in result.detail.lower()


def test_gemini_error_maps_auth_failure():
    error = gemini.GeminiError(
        "denied",
        status=401,
    )

    result = gemini_error(error)

    assert result.status_code == 502
    assert "rejected" in result.detail


def test_gemini_error_maps_unknown_status():
    error = gemini.GeminiError(
        "weird",
        status=418,
    )

    result = gemini_error(error)

    assert result.status_code == 502
