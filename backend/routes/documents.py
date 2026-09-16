file_path = UPLOAD_DIR / file.filename

content = await file.read()
file_path.write_bytes(content)

try:
    text = read_text_file(str(file_path))
    chunks = chunk_text(text)

    vector_store.remove_by_filename(file.filename)

    for index, chunk in enumerate(chunks):
        embedding = create_embedding(chunk)

        vector_store.add(
            embedding,
            {
                "filename": file.filename,
                "chunk_index": index,
                "text": chunk,
                "embedding": embedding,
            },
        )

except (FileNotFoundError, ValueError) as error:
    raise HTTPException(
        status_code=400,
        detail=str(error),
    ) from error
    @router.delete("/{filename}")
def delete_document(filename: str):
    file_path = UPLOAD_DIR / filename

    document_exists = any(
        item["filename"] == filename
        for item in vector_store.metadata
    )

    if not document_exists and not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    vector_store.remove_by_filename(filename)

    if file_path.exists():
        file_path.unlink()

    return {
        "message": "Document deleted successfully",
        "filename": filename,
    }