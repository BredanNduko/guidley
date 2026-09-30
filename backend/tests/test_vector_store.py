import pytest

from services.vector_store import VectorStore


@pytest.fixture
def store(tmp_path):
    return VectorStore(
        dimension=3,
        index_path=str(tmp_path / "index.faiss"),
        metadata_path=str(tmp_path / "metadata.json"),
    )


def test_empty_store_returns_no_results(store):
    assert store.search([1.0, 0.0, 0.0]) == []


def test_add_and_search(store):
    store.add(
        [1.0, 0.0, 0.0],
        {
            "filename": "policy.txt",
            "chunk_index": 0,
            "text": "First chunk",
            "embedding": [1.0, 0.0, 0.0],
        },
    )

    store.add(
        [0.0, 1.0, 0.0],
        {
            "filename": "guide.txt",
            "chunk_index": 0,
            "text": "Second chunk",
            "embedding": [0.0, 1.0, 0.0],
        },
    )

    results = store.search([1.0, 0.0, 0.0], top_k=1)

    assert len(results) == 1
    assert results[0]["metadata"]["filename"] == "policy.txt"


def test_remove_by_filename(store):
    for filename, vector in (
        ("policy.txt", [1.0, 0.0, 0.0]),
        ("guide.txt", [0.0, 1.0, 0.0]),
    ):
        store.add(
            vector,
            {
                "filename": filename,
                "chunk_index": 0,
                "text": filename,
                "embedding": vector,
            },
        )

    store.remove_by_filename("policy.txt")

    assert store.index.ntotal == 1
    assert store.metadata[0]["filename"] == "guide.txt"


def test_clear(store):
    store.add(
        [1.0, 0.0, 0.0],
        {
            "filename": "policy.txt",
            "chunk_index": 0,
            "text": "First chunk",
            "embedding": [1.0, 0.0, 0.0],
        },
    )

    store.clear()

    assert store.index.ntotal == 0
    assert store.metadata == []


def test_persists_to_disk(tmp_path):
    path = tmp_path / "index.faiss"
    metadata_path = tmp_path / "metadata.json"

    first = VectorStore(
        dimension=3,
        index_path=str(path),
        metadata_path=str(metadata_path),
    )

    first.add(
        [1.0, 0.0, 0.0],
        {
            "filename": "policy.txt",
            "chunk_index": 0,
            "text": "First chunk",
            "embedding": [1.0, 0.0, 0.0],
        },
    )

    second = VectorStore(
        dimension=3,
        index_path=str(path),
        metadata_path=str(metadata_path),
    )

    assert second.index.ntotal == 1
    assert second.metadata[0]["filename"] == "policy.txt"
