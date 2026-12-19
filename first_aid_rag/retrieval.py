# Loads the FAISS index and retrieves the closest first-aid protocol for a query.
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.35  # tune this using your test queries
_model = _index = _meta = None

def _load():
    global _model, _index, _meta
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
        _index = faiss.read_index("first_aid_index.faiss")
        with open("first_aid_meta.json") as f:
            _meta = json.load(f)

def retrieve_protocol(situation: str):
    """Returns (entry_or_None, similarity_score)."""
    try:
        _load()
        q = _model.encode([situation], convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)
        scores, idx = _index.search(q, 1)
        score, i = float(scores[0][0]), int(idx[0][0])
        if score < SIMILARITY_THRESHOLD:
            return None, score
        return _meta[i], score
    except Exception:
        return None, 0.0  # retrieval failure falls back to general guidance
