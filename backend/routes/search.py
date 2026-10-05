import time

from fastapi import (
    APIRouter,
    HTTPException,
)
from openai import OpenAIError
from pydantic import BaseModel

from services.embeddings import create_embedding_with_fallback
from services.gemini import GeminiError
from services.llm import generate_answer
from services.metrics import (
    get_metrics,
    record_latency,
)
from services.provider_errors import (
    gemini_error,
    provider_error,
)
from services.query_logger import log_query
from services.vector_store import vector_store

router = APIRouter(
    prefix="/search",
    tags=["Search"],
)


class SearchRequest(BaseModel):
    question: str


@router.post("/")
def search_documents(request: SearchRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty",
        )

    started_at = time.perf_counter()

    try:
        question_embedding = create_embedding_with_fallback(
            request.question
        )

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

        latency = time.perf_counter() - started_at

        record_latency(latency)
        log_query(
            request.question,
            latency,
            len(sources),
        )

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources,
        }

    except HTTPException:
        raise

    except GeminiError as error:
        raise gemini_error(error) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except OpenAIError as error:
        raise provider_error(error) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error


@router.get("/metrics")
def read_metrics():
    return get_metrics()
