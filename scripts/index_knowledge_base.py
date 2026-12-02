from pathlib import Path

from support_agent.rag.chunking import chunk_markdown_document
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.loaders import load_knowledge_base
from support_agent.rag.qdrant import (
    create_qdrant_client,
    upsert_knowledge_chunks,
)

KNOWLEDGE_BASE_PATH = Path("knowledge_base")


def main() -> None:
    documents = load_knowledge_base(KNOWLEDGE_BASE_PATH)

    chunks = [
        chunk for document in documents for chunk in chunk_markdown_document(document)
    ]

    embedding_service = EmbeddingService()
    vectors = embedding_service.embed_chunks(chunks)

    client = create_qdrant_client()

    try:
        indexed_count = upsert_knowledge_chunks(
            client=client,
            chunks=chunks,
            vectors=vectors,
        )
    finally:
        client.close()

    print("\nKnowledge base indexing completed")
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Indexed points: {indexed_count}")


if __name__ == "__main__":
    main()
