from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import QdrantBM25Search


def main() -> None:
    language = DocumentLanguage(input("Enter language (en/bg): ").strip().lower())
    query = input("Enter a question: ").strip()

    client = create_qdrant_client()
    try:
        search_engine = QdrantBM25Search(client=client)
        results = search_engine.search(
            query=query,
            limit=3,
            language=language,
        )
    finally:
        client.close()

    print(f"\nQuery: {query}\n")

    for position, result in enumerate(results, start=1):
        print(f"{position}. {result.chunk.document_title}")
        print(f"   Section: {result.chunk.section_title}")
        print(f"   Language: {result.chunk.language.value}")
        print(f"   Score: {result.score:.4f}")
        print(f"   Text: {result.chunk.content}\n")


if __name__ == "__main__":
    main()
