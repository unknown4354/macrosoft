from fastapi import APIRouter
from app.services.retriever import Retriever
from app.services.llm_service import LLMService
from app.services.knowledge_graph import KnowledgeGraph
from app.models.schemas import QueryRequest, QueryResponse

router = APIRouter(prefix="/api/query", tags=["Query"])


@router.post("/", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    retriever = Retriever()
    llm = LLMService()
    kg = KnowledgeGraph.get_instance()

    modality_strings = [m.value for m in request.modalities]
    retrieval = retriever.retrieve(
        query=request.query,
        modalities=modality_strings,
        top_k=request.top_k,
        use_reranker=request.use_reranker,
        use_kg=request.use_knowledge_graph,
    )

    answer = llm.generate_response(
        query=request.query,
        context=retrieval["results"],
        kg_context=retrieval.get("kg_context"),
    )

    sources = [{
        "id": r["id"],
        "source": r.get("metadata", {}).get("source", "unknown"),
        "modality": r.get("modality", "text"),
        "score": round(1.0 - r.get("distance", 0), 4),
        "preview": r["content"][:200],
    } for r in retrieval["results"]]

    kg_data = None
    if request.use_knowledge_graph:
        kg_data = kg.get_subgraph(max_nodes=30)

    return QueryResponse(
        answer=answer,
        sources=sources,
        knowledge_graph=kg_data,
        modalities_used=list(set(s["modality"] for s in sources)) if sources else modality_strings,
    )
