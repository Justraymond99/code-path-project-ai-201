"""Embed chunks and persist to ChromaDB."""
import json

import chromadb
from sentence_transformers import SentenceTransformer

from chunk import chunk_documents
from config import (
    CHROMA_DIR,
    CHUNKS_CACHE,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
)


def build_index(reset: bool = True) -> tuple[list[dict], chromadb.Collection]:
    chunks = chunk_documents()
    CHUNKS_CACHE.write_text(json.dumps(chunks, indent=2), encoding="utf-8")

    model = SentenceTransformer(EMBEDDING_MODEL)
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True).tolist()

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except (ValueError, chromadb.errors.NotFoundError):
            pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    ids = [f"{c['source']}_{c['chunk_index']}" for c in chunks]
    metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    print(f"Indexed {len(chunks)} chunks into {CHROMA_DIR}")
    return chunks, collection


if __name__ == "__main__":
    build_index()
