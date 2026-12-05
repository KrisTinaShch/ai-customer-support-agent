from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from support_agent.api.chat import router
from support_agent.llm.citations import (
    CitedSource,
    InvalidCitationError,
    MissingCitationError,
)
from support_agent.llm.client import (
    EmptyModelResponseError,
    ModelError,
    ModelResponseError,
    ModelTimeoutError,
    ModelUnavailableError,
)
from support_agent.llm.prompts import EmptyContextError
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.services.rag_answer import (
    RagAnswer,
    RagAnswerService,
)


def _make_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="shipping-policy-bg:4",
        document_id="shipping-policy-bg",
        source_id="shipping-policy",
        language=DocumentLanguage.BULGARIAN,
        category=DocumentCategory.POLICY,
        document_title="Доставка и проследяване",
        section_title="Промяна на адреса за доставка",
        chunk_index=4,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content="Адресът не може да бъде променен след изпращането.",
        source_path=Path("shipping.bg.md"),
    )


def _create_test_client(
    service: RagAnswerService,
) -> TestClient:
    app = FastAPI()
    app.state.rag_answer_service = service
    app.include_router(router)

    return TestClient(app)


def test_chat_returns_generated_answer_and_sources() -> None:
    chunk = _make_chunk()

    service = Mock(spec=RagAnswerService)
    service.answer = AsyncMock(
        return_value=RagAnswer(
            answer=("Адресът не може да бъде променен след изпращането. [Source 1]"),
            sources=(
                CitedSource(
                    position=1,
                    chunk=chunk,
                ),
            ),
        )
    )

    client = _create_test_client(service)

    response = client.post(
        "/chat",
        json={
            "question": "  Мога ли да променя адреса?  ",
            "language": "bg",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": ("Адресът не може да бъде променен след изпращането. [Source 1]"),
        "sources": [
            {
                "position": 1,
                "chunk_id": "shipping-policy-bg:4",
                "document_title": "Доставка и проследяване",
                "section_title": "Промяна на адреса за доставка",
                "content": ("Адресът не може да бъде променен след изпращането."),
            }
        ],
    }

    service.answer.assert_awaited_once_with(
        question="Мога ли да променя адреса?",
        language=DocumentLanguage.BULGARIAN,
    )


def test_chat_returns_not_found_when_context_is_empty() -> None:
    service = Mock(spec=RagAnswerService)
    service.answer = AsyncMock(
        side_effect=EmptyContextError("At least one knowledge chunk is required.")
    )

    client = _create_test_client(service)

    response = client.post(
        "/chat",
        json={
            "question": "Unknown question",
            "language": "en",
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "No relevant knowledge was found."}


@pytest.mark.parametrize(
    "citation_error",
    [
        MissingCitationError("Generated answer does not contain source citations."),
        InvalidCitationError("Generated answer references an invalid source."),
    ],
)
def test_chat_rejects_invalid_model_citations(
    citation_error: ValueError,
) -> None:
    service = Mock(spec=RagAnswerService)
    service.answer = AsyncMock(
        side_effect=citation_error,
    )

    client = _create_test_client(service)

    response = client.post(
        "/chat",
        json={
            "question": "Can I return this product?",
            "language": "en",
        },
    )

    assert response.status_code == 502
    assert response.json() == {
        "detail": ("The model returned invalid source citations.")
    }


@pytest.mark.parametrize(
    (
        "model_error",
        "expected_status",
        "expected_detail",
    ),
    [
        (
            ModelTimeoutError("The language model request timed out."),
            504,
            "The language model request timed out.",
        ),
        (
            ModelUnavailableError("The language model is unavailable."),
            503,
            "The language model is unavailable.",
        ),
        (
            ModelResponseError("Ollama returned an error."),
            502,
            "The language model returned an invalid response.",
        ),
        (
            EmptyModelResponseError("Ollama returned an empty response."),
            502,
            "The language model returned an invalid response.",
        ),
    ],
)
def test_chat_converts_model_errors_to_http_responses(
    model_error: ModelError,
    expected_status: int,
    expected_detail: str,
) -> None:
    service = Mock(spec=RagAnswerService)
    service.answer = AsyncMock(
        side_effect=model_error,
    )

    client = _create_test_client(service)

    response = client.post(
        "/chat",
        json={
            "question": "Can I return this product?",
            "language": "en",
        },
    )

    assert response.status_code == expected_status
    assert response.json() == {
        "detail": expected_detail,
    }
