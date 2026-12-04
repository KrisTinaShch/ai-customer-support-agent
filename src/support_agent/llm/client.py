from ollama import AsyncClient, ChatResponse


class EmptyModelResponseError(RuntimeError):
    pass

class OllamaChatClient:
    def __init__(
        self,
        base_url: str,
        model: str,
    ) -> None:
        self.model = model
        self.client = AsyncClient(host=base_url)

    async def generate(
            self,
            *,
            system_prompt: str,
            user_prompt: str,
    ) -> str:
        response: ChatResponse = await self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            stream=False,
            think=False,
        )

        content = response.message.content

        if not content:
            raise EmptyModelResponseError(
                "Ollama returned an empty response."
            )

        return content.strip()

    async def close(self) -> None:
        await self.client.close()