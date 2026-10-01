"""Extractive answer generation used when no OpenAI provider is available.

Picks the retrieved chunks that share the most words with the question and
presents them as the answer. No model is involved, so this is only a
development fallback; real answers come from generate_answer in llm.py.
"""

import re

from services.local_embeddings import tokenize

_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "do",
    "does",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "many",
    "much",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
}


def _score(question_tokens: set[str], text: str) -> int:
    return len(
        question_tokens & set(tokenize(text))
    )


def generate_local_answer(
    question: str,
    chunks: list[dict],
) -> str:
    if not chunks:
        return "I could not find relevant information in the available documents."

    question_tokens = {
        token
        for token in tokenize(question)
        if token not in _STOP_WORDS
    }

    scored = []

    for chunk in chunks:
        text = chunk["metadata"]["text"]
        scored.append(
            (
                _score(question_tokens, text),
                text.strip(),
            )
        )

    best = max(score for score, _ in scored)

    if best == 0:
        passages = [
            text for _, text in scored[:2]
        ]
    else:
        passages = [
            text
            for score, text in scored
            if score == best
        ][:2]

    body = "\n\n".join(
        re.sub(r"\s+", " ", passage).strip()
        for passage in passages
    )

    sources = sorted(
        {
            chunk["metadata"]["filename"]
            for chunk in chunks
        }
    )

    return (
        f"{body}\n\n"
        f"(Local mode: extracted from "
        f"{', '.join(sources)}. "
        "Set OPENAI_API_KEY for generated answers.)"
    )
