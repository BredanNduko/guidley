from unittest.mock import MagicMock

import pytest

from services import embeddings


@pytest.fixture(autouse=True)
def provider_mode(monkeypatch):
    """Run these tests against the OpenAI path, not local mode."""
    monkeypatch.delenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        raising=False,
    )


def test_create_embedding():
    mock_response = MagicMock()
    mock_response.data = [
        MagicMock(embedding=[0.1, 0.2, 0.3])
    ]

    original_client = embeddings.client
    embeddings.client = MagicMock()
    embeddings.client.embeddings.create.return_value = mock_response

    try:
        result = embeddings.create_embedding("Hello world")
    finally:
        embeddings.client = original_client

    assert result == [0.1, 0.2, 0.3]


def test_empty_text():
    with pytest.raises(ValueError):
        embeddings.create_embedding("")


def test_missing_api_key():
    original_client = embeddings.client
    embeddings.client = None

    try:
        with pytest.raises(RuntimeError):
            embeddings.create_embedding("Hello world")
    finally:
        embeddings.client = original_client
