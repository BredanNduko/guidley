import hashlib
import json
from pathlib import Path


CACHE_FILE = Path("data/embedding_cache.json")


def _load_cache():
    if not CACHE_FILE.exists():
        return {}

    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def _save_cache(cache):
    CACHE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        CACHE_FILE,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(cache, file, indent=2)


def get_text_hash(text: str) -> str:
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def get_cached_embedding(text: str):
    cache = _load_cache()
    return cache.get(get_text_hash(text))


def save_embedding(text: str, embedding: list[float]):
    cache = _load_cache()

    cache[get_text_hash(text)] = embedding

    _save_cache(cache)