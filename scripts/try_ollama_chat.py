import asyncio

from support_agent.core.config import Settings
from support_agent.llm.client import OllamaChatClient

SYSTEM_PROMPT = """
You are an AI customer support assistant.

Follow these rules:
- Use only the information from the provided context.
- Do not add facts that are not present in the context.
- Answer in the same language as the question.
- If the context does not contain the answer, say that you do not have enough information.
- Keep the answer concise.
""".strip()


USER_PROMPT = """
Context:
The delivery address can be changed only before the order has been packed.
The address cannot be changed after the order has been transferred to the carrier.

Question:
Мога ли да променя адреса за доставка, след като поръчката е предадена на куриера?
""".strip()


async def main() -> None:
    settings = Settings()

    client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    try:
        answer = await client.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
        )
    finally:
        await client.close()

    print("\nGenerated answer:\n")
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())
