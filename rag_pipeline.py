
from pathlib import Path
import chromadb

# Folders are relative to this Python file.
BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
DB_DIR = BASE_DIR / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_DIR))

COLLECTION_NAME = "mediguide_first_aid"


def split_into_chunks(text: str) -> list[str]:
    """Split documents into manageable paragraph-based chunks."""
    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        if len(current_chunk) + len(paragraph) > 900:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = paragraph
        else:
            current_chunk = (
                f"{current_chunk}\n\n{paragraph}"
                if current_chunk
                else paragraph
            )

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def build_knowledge_base():
    """Read source files and store their chunks in ChromaDB."""
    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(
            f"Knowledge folder not found: {KNOWLEDGE_DIR}"
        )

    files = sorted(KNOWLEDGE_DIR.glob("*.txt"))

    if not files:
        raise ValueError("No .txt documents found in knowledge_base.")

    # Rebuild the collection to prevent duplicate chunks on re-indexing.
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Curated first-aid reference material"},
    )

    ids = []
    documents = []
    metadatas = []

    for file_path in files:
        text = file_path.read_text(encoding="utf-8")

        for index, chunk in enumerate(split_into_chunks(text)):
            ids.append(f"{file_path.stem}_{index}")
            documents.append(chunk)
            metadatas.append({"source": file_path.name})

    if not documents:
        raise ValueError("No usable text chunks were found.")

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )

    print(f"Indexed {len(documents)} chunks from {len(files)} files.")


def retrieve_context(query: str, top_k: int = 3) -> list[dict]:
    """Retrieve the most relevant reference chunks."""
    if not query.strip():
        return []

    try:
        collection = client.get_collection(COLLECTION_NAME)
    except Exception as exc:
        raise RuntimeError(
            "Knowledge base is not indexed. Run rag_pipeline.py first."
        ) from exc

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    retrieved = []

    if results["documents"]:
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        distances = results["distances"][0]

        for document, metadata, distance in zip(docs, metas, distances):
            retrieved.append({
                "text": document,
                "source": metadata.get("source", "unknown"),
                "distance": distance,
            })

    return retrieved


if __name__ == "__main__":
    build_knowledge_base()

    print("\nTesting retrieval...")
    matches = retrieve_context(
        "What first-aid guidance applies to a burn?",
        top_k=3,
    )

    for index, match in enumerate(matches, start=1):
        print(f"\n--- Result {index} ---")
        print("Source:", match["source"])
        print(match["text"])
