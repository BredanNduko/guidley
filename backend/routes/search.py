import time
from services.metrics import record_latency
from services.query_logger import log_query
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.embeddings import create_embedding
from services.llm import generate_answer
from services.vector_store import vector_store

router = APIRouter(prefix="/search", tags=["Search"])


class SearchRequest(BaseModel):
    question: str


@router.post("/")
def search_documents(request: SearchRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty",
        )

    try:
        question_embedding = create_embedding(request.question)

        results = vector_store.search(
            question_embedding,
            top_k=3,
        )

        answer = generate_answer(
            request.question,
            results,
        )

        sources = [
            {
                "filename": result["metadata"]["filename"],
                "chunk_index": result["metadata"]["chunk_index"],
                "text": result["metadata"]["text"],
            }
            for result in results
        ]

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error