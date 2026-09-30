from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.documents import router as documents_router
from routes.search import router as search_router
from services.embeddings import is_configured
from services.vector_store import vector_store

app = FastAPI(
    title="Guidely API",
    description="Internal knowledge assistant API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(search_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Guidely API",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    filenames = {
        item["filename"]
        for item in vector_store.metadata
    }

    return {
        "status": "healthy",
        "openai_configured": is_configured(),
        "documents": len(filenames),
        "chunks": len(vector_store.metadata),
    }


@app.get("/metrics")
def read_metrics():
    from services.metrics import get_metrics

    return get_metrics()
