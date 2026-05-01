from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ModalityType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    PDF = "pdf"
    DOCUMENT = "document"


class QueryRequest(BaseModel):
    query: str
    modalities: list[ModalityType] = [ModalityType.TEXT]
    top_k: int = 5
    use_reranker: bool = True
    use_knowledge_graph: bool = True


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]
    knowledge_graph: Optional[dict] = None
    modalities_used: list[str]


class IngestResponse(BaseModel):
    message: str
    document_id: str
    modality: str
    chunks_created: int


class KnowledgeGraphResponse(BaseModel):
    nodes: list[dict]
    edges: list[dict]
    stats: dict


class HealthResponse(BaseModel):
    status: str
    collections: dict
    knowledge_graph_stats: dict
