from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"

@lru_cache
def _get_model() -> TextEmbedding:
    return TextEmbedding(model_name=MODEL_NAME)

def embed_texts(texts: list[str]) -> np.ndarray:
    return np.array(list(_get_model().embed(texts)))