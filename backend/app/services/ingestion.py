import os
import uuid
from PyPDF2 import PdfReader
from docx import Document
from PIL import Image
import io
from app.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.knowledge_graph import KnowledgeGraph


class IngestionService:
    def __init__(self):
        self.embedding_service = EmbeddingService.get_instance()
        self.vector_store = VectorStore.get_instance()
        self.knowledge_graph = KnowledgeGraph.get_instance()

    def chunk_text(self, text: str) -> list[str]:
        words = text.split()
        chunks = []
        for i in range(0, len(words), settings.CHUNK_SIZE - settings.CHUNK_OVERLAP):
            chunk = " ".join(words[i:i + settings.CHUNK_SIZE])
            if chunk.strip():
                chunks.append(chunk)
        return chunks if chunks else [text]

    def ingest_pdf(self, file_bytes: bytes, filename: str) -> dict:
        doc_id = str(uuid.uuid4())
        reader = PdfReader(io.BytesIO(file_bytes))
        full_text = ""
        for page in reader.pages:
            text = page.extract_text() or ""
            full_text += text + "\n"

        chunks = self.chunk_text(full_text)
        embeddings = self.embedding_service.embed_text(chunks)
        metadata = [{"source": filename, "doc_id": doc_id, "modality": "pdf", "chunk_index": str(i)} for i in range(len(chunks))]
        self.vector_store.add_text(chunks, embeddings, metadata)
        self.knowledge_graph.add_document(doc_id, full_text[:2000], "pdf", {"filename": filename})

        return {"doc_id": doc_id, "modality": "pdf", "chunks_created": len(chunks)}

    def ingest_document(self, file_bytes: bytes, filename: str) -> dict:
        doc_id = str(uuid.uuid4())
        doc = Document(io.BytesIO(file_bytes))
        full_text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])

        chunks = self.chunk_text(full_text)
        embeddings = self.embedding_service.embed_text(chunks)
        metadata = [{"source": filename, "doc_id": doc_id, "modality": "document", "chunk_index": str(i)} for i in range(len(chunks))]
        self.vector_store.add_text(chunks, embeddings, metadata)
        self.knowledge_graph.add_document(doc_id, full_text[:2000], "document", {"filename": filename})

        return {"doc_id": doc_id, "modality": "document", "chunks_created": len(chunks)}

    def ingest_text(self, text: str, source: str = "direct_input") -> dict:
        doc_id = str(uuid.uuid4())
        chunks = self.chunk_text(text)
        embeddings = self.embedding_service.embed_text(chunks)
        metadata = [{"source": source, "doc_id": doc_id, "modality": "text", "chunk_index": str(i)} for i in range(len(chunks))]
        self.vector_store.add_text(chunks, embeddings, metadata)
        self.knowledge_graph.add_document(doc_id, text[:2000], "text", {"source": source})

        return {"doc_id": doc_id, "modality": "text", "chunks_created": len(chunks)}

    def ingest_image(self, file_bytes: bytes, filename: str) -> dict:
        doc_id = str(uuid.uuid4())
        image = Image.open(io.BytesIO(file_bytes))
        description = f"Image file: {filename}, Size: {image.size[0]}x{image.size[1]}, Mode: {image.mode}"

        file_path = os.path.join(settings.UPLOAD_DIR, f"{doc_id}_{filename}")
        with open(file_path, "wb") as f:
            f.write(file_bytes)

        embedding = self.embedding_service.embed_image_as_text(file_bytes)
        metadata = [{"source": filename, "doc_id": doc_id, "modality": "image", "file_path": file_path, "width": str(image.size[0]), "height": str(image.size[1])}]
        self.vector_store.add_image([description], [embedding], metadata)
        self.knowledge_graph.add_document(doc_id, description, "image", {"filename": filename})

        return {"doc_id": doc_id, "modality": "image", "chunks_created": 1}

    def ingest_audio(self, file_bytes: bytes, filename: str) -> dict:
        doc_id = str(uuid.uuid4())
        description = f"Audio file: {filename}"

        file_path = os.path.join(settings.UPLOAD_DIR, f"{doc_id}_{filename}")
        with open(file_path, "wb") as f:
            f.write(file_bytes)

        embedding = self.embedding_service.embed_audio(file_bytes)
        metadata = [{"source": filename, "doc_id": doc_id, "modality": "audio", "file_path": file_path}]
        self.vector_store.add_audio([description], [embedding], metadata)
        self.knowledge_graph.add_document(doc_id, description, "audio", {"filename": filename})

        return {"doc_id": doc_id, "modality": "audio", "chunks_created": 1}
