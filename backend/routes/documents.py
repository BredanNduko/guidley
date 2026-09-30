from collections import Counter
from pathlib import Path

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
)
from openai import OpenAIError

from services.document_service import (
    process_all_documents,
    process_document,
)
from services.provider_errors import provider_error
from services.vector_store import vector_store

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

UPLOAD_DIR = Path("data/uploads")


def _list_documents() -> dict:
    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    chunk_counts = Counter(
        item["filename"]
        for item in vector_store.metadata
    )

    documents = []

    for file_path in sorted(UPLOAD_DIR.glob("*.txt")):
        documents.append(
            {
                "filename": file_path.name,
                "chunk_count": chunk_counts.get(
                    file_path.name,
                    0,
                ),
            }
        )

    for filename, chunk_count in chunk_counts.items():
        if not (UPLOAD_DIR / filename).exists():
            documents.append(
                {
                    "filename": filename,
                    "chunk_count": chunk_count,
                }
            )

    return {
        "documents": documents,
        "count": len(documents),
    }


@router.get("/")
def list_documents():
    return _list_documents()


@router.post("/")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="A filename is required",
        )

    if not filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are supported",
        )

    content = await file.read()

    if not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = UPLOAD_DIR / filename
    file_path.write_bytes(content)

    try:
        chunk_count = process_document(str(file_path))
    except (FileNotFoundError, ValueError) as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error
    except OpenAIError as error:
        file_path.unlink(missing_ok=True)

        raise provider_error(error) from error

    return {
        "message": "Document uploaded successfully",
        "filename": filename,
        "chunk_count": chunk_count,
    }


@router.post("/reindex")
def reindex_documents():
    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    try:
        document_count, chunk_count = process_all_documents(
            str(UPLOAD_DIR)
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error
    except OpenAIError as error:
        raise provider_error(error) from error

    return {
        "message": "Documents reindexed successfully",
        "document_count": document_count,
        "chunk_count": chunk_count,
    }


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

    file_path.unlink(missing_ok=True)

    return {
        "message": "Document deleted successfully",
        "filename": filename,
    }
