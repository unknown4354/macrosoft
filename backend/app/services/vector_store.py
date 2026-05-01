import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import settings
import uuid


class VectorStore:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.text_collection = self.client.get_or_create_collection(
            name="text_embeddings",
            metadata={"hnsw:space": "cosine"},
        )
        self.image_collection = self.client.get_or_create_collection(
            name="image_embeddings",
            metadata={"hnsw:space": "cosine"},
        )
        self.audio_collection = self.client.get_or_create_collection(
            name="audio_embeddings",
            metadata={"hnsw:space": "cosine"},
        )

    def add_text(self, texts: list[str], embeddings: list[list[float]], metadata: list[dict]) -> list[str]:
        ids = [str(uuid.uuid4()) for _ in texts]
        self.text_collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadata,
        )
        return ids

    def add_image(self, descriptions: list[str], embeddings: list[list[float]], metadata: list[dict]) -> list[str]:
        ids = [str(uuid.uuid4()) for _ in descriptions]
        self.image_collection.add(
            ids=ids,
            documents=descriptions,
            embeddings=embeddings,
            metadatas=metadata,
        )
        return ids

    def add_audio(self, descriptions: list[str], embeddings: list[list[float]], metadata: list[dict]) -> list[str]:
        ids = [str(uuid.uuid4()) for _ in descriptions]
        self.audio_collection.add(
            ids=ids,
            documents=descriptions,
            embeddings=embeddings,
            metadatas=metadata,
        )
        return ids

    def query_text(self, query_embedding: list[float], top_k: int = 5) -> dict:
        if self.text_collection.count() == 0:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        return self.text_collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.text_collection.count()),
        )

    def query_image(self, query_embedding: list[float], top_k: int = 5) -> dict:
        if self.image_collection.count() == 0:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        return self.image_collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.image_collection.count()),
        )

    def query_audio(self, query_embedding: list[float], top_k: int = 5) -> dict:
        if self.audio_collection.count() == 0:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        return self.audio_collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.audio_collection.count()),
        )

    def get_stats(self) -> dict:
        return {
            "text_documents": self.text_collection.count(),
            "image_documents": self.image_collection.count(),
            "audio_documents": self.audio_collection.count(),
        }
