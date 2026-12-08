from typing import Any, TypeVar

import httpx
from ollama import (
    AsyncClient,
    ChatResponse,
    ResponseError,
)
from pydantic import BaseModel, ValidationError

StructuredResponseT = TypeVar(
    "StructuredResponseT",
    bound=BaseModel,
)


class ModelError(RuntimeError):
    pass


class ModelUnavailableError(ModelError):
    pass


class ModelTimeoutError(ModelError):
    pass


class ModelResponseError(ModelError):
    pass


class InvalidStructuredResponseError(ModelResponseError):
    pass


class EmptyModelResponseError(ModelError):
    pass


class OllamaChatClient:
    def __init__(
        self,
        base_url: str,
        model: str,
        timeout_seconds: float = 120.0,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("Ollama timeout must be greater than zero.")

        if temperature < 0:
            raise ValueError("Ollama temperature must not be negative.")

        self.model = model
        self.temperature = temperature
        self.seed = seed
        self.client = AsyncClient(
            host=base_url,
            timeout=timeout_seconds,
        )

    async def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        return await self._generate_content(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format=None,
        )

    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[StructuredResponseT],
    ) -> StructuredResponseT:
        content = await self._generate_content(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format=response_model.model_json_schema(),
        )

        try:
            return response_model.model_validate_json(content)
        except ValidationError as error:
            raise InvalidStructuredResponseError(
                "Ollama returned an invalid structured response."
            ) from error

    async def _generate_content(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_format: dict[str, Any] | None,
    ) -> str:
        try:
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
                format=response_format,
                options={
                    "temperature": self.temperature,
                    "seed": self.seed,
                },
            )
        except httpx.TimeoutException as error:
            raise ModelTimeoutError("The language model request timed out.") from error
        except httpx.RequestError as error:
            raise ModelUnavailableError("The language model is unavailable.") from error
        except ResponseError as error:
            raise ModelResponseError(
                f"Ollama returned an error: {error.error}"
            ) from error

        content = (response.message.content or "").strip()

        if not content:
            raise EmptyModelResponseError("Ollama returned an empty response.")

        return content

    async def close(self) -> None:
        await self.client.close()
