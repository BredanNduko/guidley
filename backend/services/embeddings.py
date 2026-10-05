import os

from dotenv import load_dotenv
from openai import (
    OpenAI,
    OpenAIError,
)

load_dotenv()

EMBEDDING_MODEL = "text-embedding-3-small"


def _build_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


client = _build_client()


def local_mode_enabled() -> bool:
    return os.getenv(
        "GUIDELY_LOCAL_EMBEDDINGS",
        "",
    ).strip().lower() in ("1", "true", "yes")


def provider_fallback_enabled() -> bool:
    """Fall back to local embeddings when the provider is unusable.

    Useful when the key is valid but the account has no credits, which is a
    billing state rather than a configuration error.
    """
    return os.getenv(
        "GUIDELY_FALLBACK_LOCAL",
        "",
    ).strip().lower() in ("1", "true", "yes")


def is_configured() -> bool:
    return client is not None or local_mode_enabled()


def create_embedding(text: str) -> list[float]:
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    if local_mode_enabled():
        from services.local_embeddings import (
            create_local_embedding,
        )

        return create_local_embedding(text)

    if client is None:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured. "
            "Add it to your .env file to enable embeddings."
        )

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )

    return response.data[0].embedding


def create_embedding_with_fallback(
    text: str,
) -> list[float]:
    """Create an embedding, falling back to local vectors on provider failure."""
    try:
        return create_embedding(text)
    except (OpenAIError, RuntimeError):
        if not provider_fallback_enabled():
            raise

        from services.local_embeddings import (
            create_local_embedding,
        )

        return create_local_embedding(text)
