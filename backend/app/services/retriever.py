from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.knowledge_graph import KnowledgeGraph


class Retriever:
    def __init__(self):
        self.embedding_service = EmbeddingService.get_instance()
        self.vector_store = VectorStore.get_instance()
        self.knowledge_graph = KnowledgeGraph.get_instance()

    def retrieve(self, query: str, modalities: list[str], top_k: int = 5, use_reranker: bool = True, use_kg: bool = True) -> dict:
        query_embedding = self.embedding_service.embed_text([query])[0]
        results = []

        if "text" in modalities or "pdf" in modalities or "document" in modalities:
            text_results = self.vector_store.query_text(query_embedding, top_k)
            for i, doc_id in enumerate(text_results["ids"][0]):
                results.append({
                    "id": doc_id,
                    "content": text_results["documents"][0][i],
                    "metadata": text_results["metadatas"][0][i],
                    "distance": text_results["distances"][0][i] if text_results["distances"][0] else 0,
                    "modality": text_results["metadatas"][0][i].get("modality", "text"),
                })

        if "image" in modalities:
            image_results = self.vector_store.query_image(query_embedding, top_k)
            for i, doc_id in enumerate(image_results["ids"][0]):
                results.append({
                    "id": doc_id,
                    "content": image_results["documents"][0][i],
                    "metadata": image_results["metadatas"][0][i],
                    "distance": image_results["distances"][0][i] if image_results["distances"][0] else 0,
                    "modality": "image",
                })

        if "audio" in modalities:
            audio_results = self.vector_store.query_audio(query_embedding, top_k)
            for i, doc_id in enumerate(audio_results["ids"][0]):
                results.append({
                    "id": doc_id,
                    "content": audio_results["documents"][0][i],
                    "metadata": audio_results["metadatas"][0][i],
                    "distance": audio_results["distances"][0][i] if audio_results["distances"][0] else 0,
                    "modality": "audio",
                })

        if use_reranker:
            results = self._rerank(query, results, top_k)

        kg_context = []
        if use_kg:
            kg_related = self.knowledge_graph.find_related(query)
            kg_context = kg_related[:5]

        return {
            "results": results[:top_k],
            "kg_context": kg_context,
        }

    def _rerank(self, query: str, results: list[dict], top_k: int) -> list[dict]:
        query_words = set(query.lower().split())
        for result in results:
            content_words = set(result["content"].lower().split())
            overlap = len(query_words & content_words)
            base_score = 1.0 - result.get("distance", 0.5)
            result["rerank_score"] = base_score + (overlap * 0.1)

        results.sort(key=lambda x: x.get("rerank_score", 0), reverse=True)
        return results[:top_k]
