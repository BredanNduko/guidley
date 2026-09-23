from services.cache import (
    get_cached_embedding,
    get_text_hash,
    save_embedding,
)


def test_text_hash_is_consistent():
    text = "Hello world"

    assert get_text_hash(text) == get_text_hash(text)


def test_embedding_cache(tmp_path, monkeypatch):
    cache_file = tmp_path / "cache.json"

    monkeypatch.setattr(
        "services.cache.CACHE_FILE",
        cache_file,
    )

    embedding = [0.1, 0.2, 0.3]

    save_embedding(
        "Hello world",
        embedding,
    )

    result = get_cached_embedding(
        "Hello world"
    )

    assert result == embedding


def test_missing_embedding_returns_none(tmp_path, monkeypatch):
    cache_file = tmp_path / "cache.json"

    monkeypatch.setattr(
        "services.cache.CACHE_FILE",
        cache_file,
    )

    result = get_cached_embedding(
        "Unknown text"
    )

    assert result is None