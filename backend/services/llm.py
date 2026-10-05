import os

from dotenv import load_dotenv
from openai import (
    OpenAI,
    OpenAIError,
)

from services import gemini

load_dotenv()

LLM_MODEL = "gpt-4o-mini"


def _build_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


client = _build_client()


def provider_fallback_enabled() -> bool:
    return os.getenv(
        "GUIDELY_FALLBACK_LOCAL",
        "",
    ).strip().lower() in ("1", "true", "yes")


def local_mode_enabled() -> bool:
    """Embeddings provider mode. Owned by services.embeddings."""
    from services.embeddings import local_mode_enabled as flag

    return flag()


def is_configured() -> bool:
    return (
        gemini.is_configured()
        or client is not None
        or local_answers_enabled()
    )


def local_answers_enabled() -> bool:
    """Force extractive local answers.

    Separate from GUIDELY_LOCAL_EMBEDDINGS, which only covers embeddings.
    """
    return os.getenv(
        "GUIDELY_LOCAL_ANSWERS",
        "",
    ).strip().lower() in ("1", "true", "yes")


def gemini_preferred() -> bool:
    if local_answers_enabled():
        return False

    preference = os.getenv(
        "GUIDELY_LLM_PROVIDER",
        "",
    ).strip().lower()

    if preference in ("gemini", "google"):
        return True

    if preference in ("openai",):
        return False

    return gemini.is_configured()


def generate_answer(
    question: str,
    chunks: list[dict],
) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not chunks:
        return "I could not find relevant information in the available documents."

    if local_answers_enabled():
        from services.local_llm import generate_local_answer

        return generate_local_answer(question, chunks)

    if gemini_preferred():
        try:
            return gemini.generate_answer(question, chunks)
        except (gemini.GeminiError, ValueError):
            if not provider_fallback_enabled():
                raise

            from services.local_llm import generate_local_answer

            return generate_local_answer(question, chunks)

    if client is None:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured. "
            "Add it to your .env file to enable answer generation."
        )

    context = "\n\n".join(
        f"Source: {chunk['metadata']['filename']}\n"
        f"{chunk['metadata']['text']}"
        for chunk in chunks
    )

    prompt = f"""
You are Guidely, an internal knowledge assistant.

Answer the user's question using only the information
provided in the document context.

If the context does not contain enough information,
say that you could not find the answer.

Keep the answer concise and easy to understand.

Question:
{question}

Document context:
{context}
"""

    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Answer questions using the provided document context.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )
    except OpenAIError:
        if not provider_fallback_enabled():
            raise

        from services.local_llm import generate_local_answer

        return generate_local_answer(question, chunks)

    return response.choices[0].message.content
