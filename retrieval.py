"""Retrieve first-aid reference passages from the MediGuide ChromaDB knowledge base.

Expected project layout:
    app.py
    retrieval.py
    rag_pipeline.py
    chroma_db/
    knowledge_base/*.txt

Run `python rag_pipeline.py` once to build/populate the collection before launching Streamlit.
"""
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "mediguide_first_aid"
TOP_K = 3
# Chroma's default MiniLM cosine distance is lower for more relevant results.
MAX_DISTANCE = 1.3


def retrieve_protocol(query: str, top_k: int = TOP_K):
    """Return (protocol_dict, similarity) in the format expected by app.py.

    protocol_dict contains `condition`, `protocol`, and `sources`.
    If the collection is missing, empty, or no relevant passage is found, return
    (None, 0.0) so the app can use its conservative fallback prompt.
    """
    query = (query or "").strip()
    if not query or not DB_DIR.exists():
        return None, 0.0

    try:
        client = chromadb.PersistentClient(path=str(DB_DIR))
        collection_names = {c.name for c in client.list_collections()}
        if COLLECTION_NAME not in collection_names:
            return None, 0.0

        collection = client.get_collection(name=COLLECTION_NAME)
        if collection.count() == 0:
            return None, 0.0

        result = collection.query(
            query_texts=[query],
            n_results=min(max(1, top_k), collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        documents = (result.get("documents") or [[]])[0]
        metadatas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        if not documents:
            return None, 0.0

        selected = []
        for doc, metadata, distance in zip(documents, metadatas, distances):
            if not doc or distance is None or float(distance) > MAX_DISTANCE:
                continue
            metadata = metadata or {}
            source = metadata.get("source", "knowledge_base")
            selected.append((doc.strip(), source, float(distance)))

        if not selected:
            return None, 0.0

        # Use the best match's distance as the displayed similarity estimate.
        best_distance = min(item[2] for item in selected)
        similarity = max(0.0, min(1.0, 1.0 - best_distance))
        sources = list(dict.fromkeys(item[1] for item in selected))
        condition = ", ".join(
            dict.fromkeys(Path(source).stem.replace("_", " ").title() for source in sources)
        )
        protocol_text = "\n\n".join(
            f"Source: {source}\n{doc}" for doc, source, _distance in selected
        )

        return {
            "condition": condition or "First-aid reference",
            "protocol": protocol_text,
            "sources": sources,
        }, similarity

    except Exception:
        # Don't crash the Streamlit app if ChromaDB is unavailable or not built yet.
        return None, 0.0
