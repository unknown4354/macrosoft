from openai import OpenAI
from app.config import settings


class LLMService:
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def generate_response(self, query: str, context: list[dict], kg_context: list[dict] = None) -> str:
        context_text = "\n\n".join([
            f"[Source: {r.get('metadata', {}).get('source', 'unknown')} | Modality: {r.get('modality', 'text')}]\n{r['content']}"
            for r in context
        ])

        kg_text = ""
        if kg_context:
            kg_text = "\n\nKnowledge Graph Relations:\n" + "\n".join([
                f"- Document {r['doc_id']} related {r['relation']} (depth: {r['depth']})"
                for r in kg_context
            ])

        prompt = f"""You are a Multi-Modal RAG assistant. Answer the user's question using ONLY the provided context from multiple data sources. If the context doesn't contain relevant information, say so honestly.

Context from retrieved documents:
{context_text}
{kg_text}

User Question: {query}

Instructions:
- Synthesize information from all provided sources
- Mention which sources/modalities contributed to your answer
- Be concise but thorough
- If information conflicts between sources, note the discrepancy

Answer:"""

        if self.client:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful Multi-Modal RAG assistant that synthesizes information from text, images, and audio sources."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=1024,
            )
            return response.choices[0].message.content

        return self._fallback_response(query, context, kg_context)

    def _fallback_response(self, query: str, context: list[dict], kg_context: list[dict] = None) -> str:
        if not context:
            return "No relevant documents found in the knowledge base. Please ingest some documents first."

        response = f"Based on {len(context)} retrieved documents:\n\n"
        modalities_seen = set()
        for i, doc in enumerate(context[:3], 1):
            modality = doc.get("modality", "text")
            modalities_seen.add(modality)
            source = doc.get("metadata", {}).get("source", "unknown")
            content_preview = doc["content"][:300]
            response += f"**Source {i}** ({modality} - {source}):\n{content_preview}\n\n"

        if kg_context:
            response += f"\n**Knowledge Graph** found {len(kg_context)} related entities connecting these documents."

        response += f"\n\n*Modalities used: {', '.join(modalities_seen)}*"
        response += "\n\n> Note: Set OPENAI_API_KEY for AI-synthesized responses. Currently showing raw retrieval results."
        return response
