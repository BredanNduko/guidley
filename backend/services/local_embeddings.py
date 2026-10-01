"""Local embeddings used when no OpenAI provider is available.

These are deterministic hashed bag-of-words vectors. They are not
semantically as good as a real embedding model, but they let the app run,
index documents and be tested with no API key and no network access.

Enable with GUIDELY_LOCAL_EMBEDDINGS=1 in .env.
"""

import hashlib
import math
import re
from collections import Counter

DIMENSION = 1536

_TOKEN_PATTERN = re.compile(r"[a-z0-9']+")


def tokenize(text: str) -> list[str]:
    return _TOKEN_PATTERN.findall(text.lower())


def create_local_embedding(text: str) -> list[float]:
    vector = [0.0] * DIMENSION

    tokens = tokenize(text)

    if not tokens:
        return vector

    counts = Counter(tokens)

    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % DIMENSION

        vector[index] += 1.0

    for token, count in counts.items():
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % DIMENSION

        vector[index] = math.log(1 + count)

    magnitude = math.sqrt(
        sum(value * value for value in vector)
    )

    if magnitude:
        vector = [value / magnitude for value in vector]

    return vector
