from pydantic import BaseModel
from typing import List, Optional
import logging
import numpy as np

logger = logging.getLogger(__name__)

DEVICE = "cuda"


class EmbeddingsRequest(BaseModel):
    texts: List[str]
    batch_size: int = 100
    model_name: str = "all-MiniLM-L6-v2"


class EmbeddingsResponse(BaseModel):
    embeddings: List[List[float]]
    model_used: str
    tokens_used: int
    error: Optional[str] = None


class EmbeddingsManager:
    """Manages sentence-transformers embeddings - lazy loading for VRAM"""

    def __init__(self, config):
        self.config = config
        self.model_name = config.EMBEDDINGS_MODEL
        self.batch_size = config.EMBEDDINGS_BATCH_SIZE
        self._model = None

    def _load_model(self):
        """Load model on-demand (lazy loading for VRAM optimization)"""
        if self._model is None:
            logger.info(f"Loading embeddings model: {self.model_name}")
            try:
                from sentence_transformers import SentenceTransformer
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
                self._model = SentenceTransformer(self.model_name, device=device)
            except ImportError as e:
                logger.error(f"Failed to import sentence-transformers: {e}")
                raise
        return self._model

    def encode(self, request: EmbeddingsRequest) -> EmbeddingsResponse:
        """Generate embeddings for texts"""
        if not request.texts:
            return EmbeddingsResponse(
                embeddings=[],
                model_used=request.model_name,
                tokens_used=0
            )

        try:
            model = self._load_model()
            all_embeddings: List[List[float]] = []
            texts = request.texts

            for i in range(0, len(texts), self.batch_size):
                batch = texts[i:i + self.batch_size]
                vectors = model.encode(
                    batch,
                    convert_to_numpy=True,
                    show_progress_bar=False
                )
                all_embeddings.extend(vectors.tolist())

            total_tokens = sum(len(t.split()) for t in texts)

            return EmbeddingsResponse(
                embeddings=all_embeddings,
                model_used=request.model_name,
                tokens_used=total_tokens
            )

        except Exception as e:
            logger.error(f"Embeddings error: {e}")
            return EmbeddingsResponse(
                embeddings=[],
                model_used=request.model_name,
                tokens_used=0,
                error=str(e)
            )

    def encode_single(self, text: str) -> List[float]:
        """Encode single text - convenience method"""
        result = self.encode(EmbeddingsRequest(texts=[text]))
        return result.embeddings[0] if result.embeddings else []

    def unload(self):
        """Unload model to free VRAM"""
        if self._model is not None:
            del self._model
            self._model = None
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except ImportError:
                pass
            logger.info("Embeddings model unloaded")

    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self._model is not None