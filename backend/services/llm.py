from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

LLM_MODEL = "gpt-4o-mini"


def generate_answer(question: str, chunks: list[dict]) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not chunks:
        return "I could not find relevant information in the available documents."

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