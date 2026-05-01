import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch
import io
import librosa
from app.config import settings


class EmbeddingService:
    _instance = None
    _text_model = None
    _clip_model = None
    _clip_processor = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self._load_models()

    def _load_models(self):
        if EmbeddingService._text_model is None:
            print("Loading text embedding model...")
            EmbeddingService._text_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("Text model loaded.")

        if EmbeddingService._clip_model is None:
            print("Loading CLIP model...")
            EmbeddingService._clip_model = CLIPModel.from_pretrained(settings.CLIP_MODEL)
            EmbeddingService._clip_processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL)
            print("CLIP model loaded.")

    def embed_text(self, texts: list[str]) -> list[list[float]]:
        embeddings = self._text_model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_image(self, image_bytes: bytes) -> list[float]:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        inputs = self._clip_processor(images=image, return_tensors="pt")
        with torch.no_grad():
            features = self._clip_model.get_image_features(**inputs)
        features = features / features.norm(p=2, dim=-1, keepdim=True)
        return features.squeeze().tolist()

    def embed_image_as_text(self, image_bytes: bytes) -> list[float]:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        description = f"Image: {image.size[0]}x{image.size[1]}, mode={image.mode}"
        return self.embed_text([description])[0]

    def embed_audio(self, audio_bytes: bytes, sr: int = 22050) -> list[float]:
        audio_array, sample_rate = librosa.load(io.BytesIO(audio_bytes), sr=sr, duration=30)
        mfccs = librosa.feature.mfcc(y=audio_array, sr=sample_rate, n_mfcc=13)
        mfcc_mean = np.mean(mfccs, axis=1)
        padded = np.zeros(384)
        padded[:len(mfcc_mean)] = mfcc_mean
        norm = np.linalg.norm(padded)
        if norm > 0:
            padded = padded / norm
        return padded.tolist()

    def embed_text_for_clip(self, text: str) -> list[float]:
        inputs = self._clip_processor(text=[text], return_tensors="pt", padding=True, truncation=True)
        with torch.no_grad():
            features = self._clip_model.get_text_features(**inputs)
        features = features / features.norm(p=2, dim=-1, keepdim=True)
        return features.squeeze().tolist()
