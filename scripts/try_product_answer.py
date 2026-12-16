import asyncio

from support_agent.core.config import Settings
from support_agent.db.session import async_session_factory
from support_agent.llm.client import OllamaChatClient
from support_agent.rag.schemas import DocumentLanguage
from support_agent.services.product_answer import ProductAnswerService
from support_agent.services.product_catalog import ProductCatalogService


async def main() -> None:
    settings = Settings()

    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    service = ProductAnswerService(
        catalog_service=ProductCatalogService(async_session_factory),
        answer_generator=chat_client,
    )

    try:
        result = await service.answer(
            question="Колко струва Карбонов статив C42 и има ли го в наличност?",
            product_query="Карбонов статив C42",
            language=DocumentLanguage.BULGARIAN,
        )

        print("\nGenerated answer:")
        print(result.answer)

        print("\nMatched products:")

        for product in result.products:
            print(f"- {product.name} ({product.sku})")
    finally:
        await chat_client.close()


if __name__ == "__main__":
    asyncio.run(main())
