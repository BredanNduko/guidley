import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

LLM_MODEL = "gpt-4o-mini"


def _build_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


client = _build_client()


def is_configured() -> bool:
    return client is not None


def generate_answer(
    question: str,
    chunks: list[dict],
) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not chunks:
        return "I could not find relevant information in the available documents."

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

    return response.choices[0].message.content
