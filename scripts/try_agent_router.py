import asyncio

from support_agent.agent.router import AgentRouter
from support_agent.core.config import Settings
from support_agent.llm.client import OllamaChatClient

MESSAGES = [
    "Какъв е срокът за връщане на продукт?",
    "Where is my order DEMO-1001?",
    "Where is order DEMO-1001? If it has not shipped, cancel it.",
    "Write a Python web scraper for me.",
]


async def main() -> None:
    settings = Settings()

    client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )
    router = AgentRouter(generator=client)

    try:
        for message in MESSAGES:
            decision = await router.decide(message=message)

            print(f"\nMessage: {message}")
            print(f"Action: {decision.action.value}")
            print(f"Order number: {decision.order_number}")
            print(f"Reason: {decision.routing_reason}")
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
