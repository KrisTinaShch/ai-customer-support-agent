import asyncio
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from ollama import (
    AsyncClient,
    ChatResponse,
    ResponseError,
)

import support_agent.llm.client as client_module
from support_agent.llm.client import (
    EmptyModelResponseError,
    InvalidStructuredResponseError,
    ModelError,
    ModelResponseError,
    ModelTimeoutError,
    ModelUnavailableError,
    OllamaChatClient,
)
from support_agent.llm.schemas import AnswerPlan


def _build_client(
    monkeypatch: pytest.MonkeyPatch,
    *,
    response: ChatResponse | None = None,
    error: Exception | None = None,
) -> tuple[OllamaChatClient, Mock]:
    sdk_client = Mock(spec=AsyncClient)
    sdk_client.chat = AsyncMock(
        return_value=response,
        side_effect=error,
    )
    sdk_client.close = AsyncMock()

    monkeypatch.setattr(
        client_module,
        "AsyncClient",
        Mock(return_value=sdk_client),
    )

    chat_client = OllamaChatClient(
        base_url="http://ollama.test",
        model="test-model",
        timeout_seconds=30.0,
    )

    return chat_client, sdk_client


def test_generate_returns_cleaned_model_content(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = ChatResponse(
        message={
            "role": "assistant",
            "content": "  Answer based on context. [Source 1]  ",
        }
    )
    chat_client, sdk_client = _build_client(
        monkeypatch,
        response=response,
    )

    answer = asyncio.run(
        chat_client.generate(
            system_prompt="System instructions",
            user_prompt="Context and question",
        )
    )

    assert answer == "Answer based on context. [Source 1]"

    sdk_client.chat.assert_awaited_once_with(
        model="test-model",
        messages=[
            {
                "role": "system",
                "content": "System instructions",
            },
            {
                "role": "user",
                "content": "Context and question",
            },
        ],
        stream=False,
        think=False,
        format=None,
        options={
            "temperature": 0.0,
            "seed": 42,
        },
    )

    asyncio.run(chat_client.close())
    sdk_client.close.assert_awaited_once_with()


def test_generate_structured_returns_validated_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = ChatResponse(
        message={
            "role": "assistant",
            "content": (
                '{"has_sufficient_context": true, '
                '"facts": ['
                '{"text": "Provide the order number.", '
                '"source_position": 1}'
                "]}"
            ),
        }
    )
    chat_client, sdk_client = _build_client(
        monkeypatch,
        response=response,
    )

    plan = asyncio.run(
        chat_client.generate_structured(
            system_prompt="Extract relevant facts.",
            user_prompt="Context and question",
            response_model=AnswerPlan,
        )
    )

    assert plan.has_sufficient_context is True
    assert len(plan.facts) == 1
    assert plan.facts[0].text == "Provide the order number."
    assert plan.facts[0].source_position == 1

    sdk_client.chat.assert_awaited_once_with(
        model="test-model",
        messages=[
            {
                "role": "system",
                "content": "Extract relevant facts.",
            },
            {
                "role": "user",
                "content": "Context and question",
            },
        ],
        stream=False,
        think=False,
        format=AnswerPlan.model_json_schema(),
        options={
            "temperature": 0.0,
            "seed": 42,
        },
    )


def test_generate_structured_rejects_invalid_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = ChatResponse(
        message={
            "role": "assistant",
            "content": ('{"has_sufficient_context": "unknown", "facts": []}'),
        }
    )
    chat_client, _ = _build_client(
        monkeypatch,
        response=response,
    )

    with pytest.raises(
        InvalidStructuredResponseError,
        match="invalid structured response",
    ):
        asyncio.run(
            chat_client.generate_structured(
                system_prompt="Extract relevant facts.",
                user_prompt="Context and question",
                response_model=AnswerPlan,
            )
        )


@pytest.mark.parametrize(
    (
        "sdk_error",
        "expected_error",
        "expected_message",
    ),
    [
        (
            httpx.ReadTimeout("Request timed out."),
            ModelTimeoutError,
            "request timed out",
        ),
        (
            httpx.ConnectError("Connection refused."),
            ModelUnavailableError,
            "model is unavailable",
        ),
        (
            ResponseError(
                "Model not found.",
                status_code=404,
            ),
            ModelResponseError,
            "Ollama returned an error",
        ),
    ],
)
def test_generate_converts_sdk_errors(
    monkeypatch: pytest.MonkeyPatch,
    sdk_error: Exception,
    expected_error: type[ModelError],
    expected_message: str,
) -> None:
    chat_client, _ = _build_client(
        monkeypatch,
        error=sdk_error,
    )

    with pytest.raises(
        expected_error,
        match=expected_message,
    ):
        asyncio.run(
            chat_client.generate(
                system_prompt="System instructions",
                user_prompt="Context and question",
            )
        )


def test_generate_rejects_empty_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = ChatResponse(
        message={
            "role": "assistant",
            "content": "   ",
        }
    )
    chat_client, _ = _build_client(
        monkeypatch,
        response=response,
    )

    with pytest.raises(
        EmptyModelResponseError,
        match="empty response",
    ):
        asyncio.run(
            chat_client.generate(
                system_prompt="System instructions",
                user_prompt="Context and question",
            )
        )


def test_client_rejects_invalid_timeout() -> None:
    with pytest.raises(
        ValueError,
        match="timeout must be greater than zero",
    ):
        OllamaChatClient(
            base_url="http://ollama.test",
            model="test-model",
            timeout_seconds=0,
        )


def test_client_rejects_negative_temperature() -> None:
    with pytest.raises(
        ValueError,
        match="temperature must not be negative",
    ):
        OllamaChatClient(
            base_url="http://ollama.test",
            model="test-model",
            temperature=-0.1,
        )
