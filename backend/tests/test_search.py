from fastapi.testclient import TestClient

from main import app
from routes import search

client = TestClient(app)


def test_empty_question():
    response = client.post(
        "/search/",
        json={"question": ""},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Question cannot be empty"


def test_search_with_results(monkeypatch):
    monkeypatch.setattr(
        search,
        "create_embedding_with_fallback",
        lambda question: [1.0, 0.0, 0.0],
    )

    monkeypatch.setattr(
        search,
        "generate_answer",
        lambda question, chunks: "Employees receive 21 days of annual leave.",
    )

    original_search = search.vector_store.search

    monkeypatch.setattr(
        search.vector_store,
        "search",
        lambda embedding, top_k=3: [
            {
                "distance": 0.1,
                "metadata": {
                    "filename": "policy.txt",
                    "chunk_index": 0,
                    "text": "Employees receive 21 days of annual leave.",
                },
            }
        ],
    )

    response = client.post(
        "/search/",
        json={
            "question": "How many annual leave days do employees receive?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == (
        "How many annual leave days do employees receive?"
    )
    assert data["answer"] == (
        "Employees receive 21 days of annual leave."
    )
    assert len(data["sources"]) == 1
    assert data["sources"][0]["filename"] == "policy.txt"

    monkeypatch.setattr(
        search.vector_store,
        "search",
        original_search,
    )


def test_search_without_api_key(monkeypatch):
    def missing_key(question):
        raise RuntimeError("OPENAI_API_KEY is not configured.")

    monkeypatch.setattr(
        search,
        "create_embedding_with_fallback",
        missing_key,
    )

    response = client.post(
        "/search/",
        json={"question": "What is annual leave?"},
    )

    assert response.status_code == 503
    assert "OPENAI_API_KEY" in response.json()["detail"]


def test_search_no_results(monkeypatch):
    monkeypatch.setattr(
        search,
        "create_embedding_with_fallback",
        lambda question: [1.0, 0.0, 0.0],
    )

    monkeypatch.setattr(
        search.vector_store,
        "search",
        lambda embedding, top_k=3: [],
    )

    response = client.post(
        "/search/",
        json={"question": "Something unknown"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sources"] == []
    assert "could not find" in data["answer"].lower()