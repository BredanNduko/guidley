from services.chunker import chunk_text


def test_chunk_text():
    text = (
        "First paragraph.\n\n"
        "Second paragraph.\n\n"
        "Third paragraph."
    )

    chunks = chunk_text(text, max_words=3)

    assert len(chunks) == 3
    assert chunks[0] == "First paragraph."
    assert chunks[1] == "Second paragraph."
    assert chunks[2] == "Third paragraph."


def test_empty_text():
    chunks = chunk_text("")

    assert chunks == []


def test_chunks_are_not_empty():
    text = "Hello world.\n\nThis is another paragraph."

    chunks = chunk_text(text)

    assert all(chunk.strip() for chunk in chunks)