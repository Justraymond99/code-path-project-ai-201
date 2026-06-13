"""Split cleaned documents into retrieval-sized chunks."""
from ingest import load_documents
from config import CHUNK_SIZE, CHUNK_OVERLAP


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text with overlap, preferring paragraph boundaries."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        if len(para) > chunk_size:
            if current:
                chunks.append(current.strip())
                current = ""
            start = 0
            while start < len(para):
                end = start + chunk_size
                chunks.append(para[start:end].strip())
                start = end - overlap if end < len(para) else end
        elif len(current) + len(para) + 2 <= chunk_size:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current.strip())
            current = para

    if current:
        chunks.append(current.strip())

    return [c for c in chunks if c]


def chunk_documents(documents: list[dict] | None = None) -> list[dict]:
    """Return chunks with source metadata and position index."""
    if documents is None:
        documents = load_documents()

    all_chunks: list[dict] = []
    for doc in documents:
        pieces = _split_text(doc["text"], CHUNK_SIZE, CHUNK_OVERLAP)
        for i, piece in enumerate(pieces):
            all_chunks.append(
                {
                    "source": doc["source"],
                    "chunk_index": i,
                    "text": piece,
                }
            )
    return all_chunks


if __name__ == "__main__":
    chunks = chunk_documents()
    print(f"Total chunks: {len(chunks)}")
    for i, c in enumerate(chunks[:5]):
        print(f"\n--- Chunk {i + 1} ({c['source']}) ---")
        print(c["text"])
