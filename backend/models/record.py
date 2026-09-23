from pydantic import BaseModel


class DocumentRecord(BaseModel):
    filename: str
    path: str
    chunk_count: int


class ChunkRecord(BaseModel):
    filename: str
    chunk_index: int
    text: str


class SourceRecord(BaseModel):
    filename: str
    chunk_index: int
    text: str


class SearchResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceRecord]


class DocumentResponse(BaseModel):
    message: str
    filename: str
    chunk_count: int


class DocumentListItem(BaseModel):
    filename: str
    chunk_count: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentListItem]
    count: int


class ReindexResponse(BaseModel):
    message: str
    document_count: int
    chunk_count: int


class HealthResponse(BaseModel):
    status: str
    openai_configured: bool
    documents: int
    chunks: int