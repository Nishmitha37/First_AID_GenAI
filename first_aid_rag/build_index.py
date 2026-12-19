# Run once (and again whenever first_aid_kb_data.py changes) to build the vector index.
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from first_aid_kb_data import FIRST_AID_KB

MODEL_NAME = "all-MiniLM-L6-v2"

def build_index():
    model = SentenceTransformer(MODEL_NAME)
    texts = [f"{e['condition']}. {e['protocol']}" for e in FIRST_AID_KB]
    emb = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)
    index = faiss.IndexFlatIP(emb.shape[1])  # inner product on normalized vectors = cosine similarity
    index.add(emb)
    faiss.write_index(index, "first_aid_index.faiss")
    with open("first_aid_meta.json", "w") as f:
        json.dump(FIRST_AID_KB, f, indent=2)
    print(f"Indexed {index.ntotal} entries.")

if __name__ == "__main__":
    build_index()
