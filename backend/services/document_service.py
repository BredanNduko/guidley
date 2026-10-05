from pathlib import Path

from services.cache import (
    get_cached_embedding,
    save_embedding,
)
from services.chunker import chunk_text
from services.embeddings import create_embedding_with_fallback
from services.parser import read_text_file
from services.vector_store import vector_store


def get_embedding(text: str) -> list[float]:
    cached = get_cached_embedding(text)

    if cached is not None:
        return cached

    embedding = create_embedding_with_fallback(text)

    save_embedding(
        text,
        embedding,
    )

    return embedding


def process_document(file_path: str) -> int:
    path = Path(file_path)

    text = read_text_file(str(path))
    chunks = chunk_text(text)

    vector_store.remove_by_filename(path.name)

    for index, chunk in enumerate(chunks):
        embedding = get_embedding(chunk)

        vector_store.add(
            embedding,
            {
                "filename": path.name,
                "chunk_index": index,
                "text": chunk,
                "embedding": embedding,
            },
        )

    return len(chunks)


def process_all_documents(
    upload_dir: str,
) -> tuple[int, int]:
    directory = Path(upload_dir)

    document_count = 0
    chunk_count = 0

    vector_store.clear()

    for file_path in directory.glob("*.txt"):
        text = read_text_file(str(file_path))
        chunks = chunk_text(text)

        for index, chunk in enumerate(chunks):
            embedding = get_embedding(chunk)

            vector_store.add(
                embedding,
                {
                    "filename": file_path.name,
                    "chunk_index": index,
                    "text": chunk,
                    "embedding": embedding,
                },
            )

        document_count += 1
        chunk_count += len(chunks)

    return document_count, chunk_count