from fastapi import APIRouter
from app.services.knowledge_graph import KnowledgeGraph
from app.services.vector_store import VectorStore
from app.models.schemas import KnowledgeGraphResponse, HealthResponse

router = APIRouter(prefix="/api", tags=["Knowledge Graph"])


@router.get("/knowledge-graph", response_model=KnowledgeGraphResponse)
async def get_knowledge_graph():
    kg = KnowledgeGraph.get_instance()
    data = kg.get_subgraph(max_nodes=100)
    return KnowledgeGraphResponse(
        nodes=data["nodes"],
        edges=data["edges"],
        stats=data["stats"],
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    vs = VectorStore.get_instance()
    kg = KnowledgeGraph.get_instance()
    return HealthResponse(
        status="healthy",
        collections=vs.get_stats(),
        knowledge_graph_stats=kg.get_stats(),
    )
