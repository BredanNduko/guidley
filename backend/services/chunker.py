def chunk_text(
    text: str,
    max_words: int = 120,
) -> list[str]:
    if not text or not text.strip():
        return []

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks: list[str] = []

    current: list[str] = []
    current_length = 0

    for paragraph in paragraphs:
        paragraph_length = len(paragraph.split())

        if current and current_length + paragraph_length > max_words:
            chunks.append("\n\n".join(current))
            current = []
            current_length = 0

        words = paragraph.split()

        if paragraph_length > max_words:
            if current:
                chunks.append("\n\n".join(current))
                current = []
                current_length = 0

            for start in range(
                0,
                paragraph_length,
                max_words,
            ):
                chunks.append(
                    " ".join(
                        words[start:start + max_words]
                    )
                )

            continue

        current.append(paragraph)
        current_length += paragraph_length

    if current:
        chunks.append("\n\n".join(current))

    return [chunk for chunk in chunks if chunk.strip()]
