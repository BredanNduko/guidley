from unittest.mock import MagicMock

import pytest

from services import embeddings


def test_create_embedding():
    mock_response = MagicMock()
    mock_response.data = [
        MagicMock(embedding=[0.1, 0.2, 0.3])
    ]

    embeddings.client = MagicMock()
    embeddings.client.embeddings.create.return_value = mock_response

    result = embeddings.create_embedding("Hello world")

    assert result == [0.1, 0.2, 0.3]


def test_empty_text():
    with pytest.raises(ValueError):
        embeddings.create_embedding("")


def test_missing_api_key():
    original_client = embeddings.client
    embeddings.client = None

    with pytest.raises(RuntimeError):
        embeddings.create_embedding("Hello world")

    embeddings.client = original_client