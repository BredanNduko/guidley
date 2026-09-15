from pydantic import BaseModel


class DocumentRecord(BaseModel):
    filename: str
    path: str
    chunk_count: int


class ChunkRecord(BaseModel):
    filename: str
    chunk_index: int
    text: str