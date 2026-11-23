import json
import math
from typing import Sequence

from sentence_transformers import SentenceTransformer

from app.core.config import settings


class EmbeddingConfigurationError(Exception):
    """Raised when the local embedding model cannot be initialized."""


_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        try:
            # Downloads the model once on first use, then loads it from the local cache.
            _model = SentenceTransformer(settings.embedding_model, device="cpu")
        except Exception as exc:
            raise EmbeddingConfigurationError(
                "Could not load the local embedding model. Check your internet connection "
                "for the first download, then retry. Details: " + str(exc)
            ) from exc
    return _model


def create_embeddings(texts: Sequence[str]) -> list[list[float]]:
    if not texts:
        return []
    model = _get_model()
    try:
        vectors = model.encode(
            list(texts),
            convert_to_numpy=True,
            normalize_embeddings=False,
            show_progress_bar=False,
        )
    except Exception as exc:
        raise EmbeddingConfigurationError(
            "The local embedding model failed while creating embeddings: " + str(exc)
        ) from exc
    return [vector.astype(float).tolist() for vector in vectors]


def serialize_embedding(vector: list[float]) -> str:
    return json.dumps(vector, separators=(",", ":"))


def deserialize_embedding(value: str) -> list[float]:
    return json.loads(value)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)
