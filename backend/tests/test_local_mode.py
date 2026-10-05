import pytest

from services import embeddings
from services.local_embeddings import (
    DIMENSION,
    create_local_embedding,
)
from services.local_llm import generate_local_answer


def test_local_embedding_has_expected_dimension():
    result = create_local_embedding("Employees get 21 days of leave.")

    assert len(result) == DIMENSION


def test_local_embedding_is_deterministic():
    first = create_local_embedding("annual leave policy")
    second = create_local_embedding("annual leave policy")

    assert first == second


def test_local_embedding_is_normalized():
    result = create_local_embedding("annual leave policy")

    magnitude = sum(value * value for value in result) ** 0.5

    assert round(magnitude, 6) == 1.0


def test_similar_text_scores_closer_than_unrelated():
    query = create_local_embedding("annual leave")
    related = create_local_embedding(
        "Employees receive annual leave each year."
    )
    unrelated = create_local_embedding(
        "The database backup runs on Sundays."
    )

    def distance(left, right):
        return sum(
            (a - b) ** 2
            for a, b in zip(left, right)
        ) ** 0.5

    assert distance(query, related) < distance(query, unrelated)


def test_local_mode_flag(monkeypatch):
    monkeypatch.delenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        raising=False,
    )

    assert embeddings.local_mode_enabled() is False

    monkeypatch.setenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        "1",
    )

    assert embeddings.local_mode_enabled() is True


def test_create_embedding_uses_local_in_local_mode(monkeypatch):
    monkeypatch.setenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        "1",
    )

    result = embeddings.create_embedding("Hello world")

    assert len(result) == DIMENSION


def test_fallback_local_used_when_provider_fails(monkeypatch):
    monkeypatch.setenv(
        "GUIDELY_FALLBACK_LOCAL",
        "1",
    )
    monkeypatch.delenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        raising=False,
    )

    def failing(text):
        raise RuntimeError("no credits")

    monkeypatch.setattr(
        embeddings,
        "create_embedding",
        failing,
    )

    result = embeddings.create_embedding_with_fallback(
        "Hello world"
    )

    assert len(result) == DIMENSION


def test_fallback_local_raises_when_disabled(monkeypatch):
    monkeypatch.setenv(
        "GUIDELY_FALLBACK_LOCAL",
        "",
    )

    def failing(text):
        raise RuntimeError("no credits")

    monkeypatch.setattr(
        embeddings,
        "create_embedding",
        failing,
    )

    with pytest.raises(RuntimeError):
        embeddings.create_embedding_with_fallback("Hello world")


def test_local_answer_without_chunks():
    answer = generate_local_answer(
        "How much annual leave?",
        [],
    )

    assert "could not find" in answer.lower()


def test_local_answer_prefers_matching_chunk():
    chunks = [
        {
            "metadata": {
                "filename": "policy.txt",
                "text": "Employees receive 21 days of annual leave.",
            }
        },
        {
            "metadata": {
                "filename": "faq.txt",
                "text": "The office wifi password is on the helpdesk page.",
            }
        },
    ]

    answer = generate_local_answer(
        "How many days of annual leave?",
        chunks,
    )

    assert "21 days" in answer
    assert "policy.txt" in answer
    assert "wifi password" not in answer
