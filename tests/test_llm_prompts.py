from datetime import date
from pathlib import Path

import pytest

from support_agent.llm.prompts import (
    EmptyContextError,
    build_answer_from_plan_prompt,
    build_rag_user_prompt,
)
from support_agent.llm.schemas import (
    AnswerPlan,
    ExtractedFact,
)
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)


def _make_chunk(
    *,
    chunk_id: str,
    section_title: str | None,
    content: str,
) -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_id="shipping-policy-en",
        source_id="shipping-policy",
        language=DocumentLanguage.ENGLISH,
        category=DocumentCategory.POLICY,
        document_title="Shipping and delivery",
        section_title=section_title,
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content=content,
        source_path=Path("shipping.en.md"),
    )


def test_build_rag_user_prompt_formats_sources_and_question() -> None:
    first_chunk = _make_chunk(
        chunk_id="shipping-policy-en:1",
        section_title="Delivery address",
        content="The address cannot be changed after shipping.",
    )
    second_chunk = _make_chunk(
        chunk_id="shipping-policy-en:2",
        section_title=None,
        content="Tracking details are sent by email.",
    )

    prompt = build_rag_user_prompt(
        question="  Can I change my delivery address?  ",
        chunks=[first_chunk, second_chunk],
    )

    assert "[Source 1]" in prompt
    assert "Chunk ID: shipping-policy-en:1" in prompt
    assert "Section: Delivery address" in prompt
    assert "The address cannot be changed after shipping." in prompt

    assert "[Source 2]" in prompt
    assert "Section: General" in prompt
    assert "Tracking details are sent by email." in prompt

    assert "Question:\nCan I change my delivery address?" in prompt
    assert prompt.index("[Source 1]") < prompt.index("[Source 2]")


@pytest.mark.parametrize("question", ["", "   "])
def test_build_rag_user_prompt_rejects_empty_question(
    question: str,
) -> None:
    chunk = _make_chunk(
        chunk_id="shipping-policy-en:1",
        section_title="Delivery address",
        content="The address cannot be changed after shipping.",
    )

    with pytest.raises(
        ValueError,
        match="Question must not be empty.",
    ):
        build_rag_user_prompt(
            question=question,
            chunks=[chunk],
        )


def test_build_rag_user_prompt_rejects_empty_context() -> None:
    with pytest.raises(
        EmptyContextError,
        match="At least one knowledge chunk is required.",
    ):
        build_rag_user_prompt(
            question="Can I change my delivery address?",
            chunks=[],
        )


def test_build_answer_from_plan_prompt_formats_facts() -> None:
    plan = AnswerPlan(
        has_sufficient_context=True,
        facts=[
            ExtractedFact(
                text="Provide the order number.",
                source_position=1,
            ),
            ExtractedFact(
                text="Provide photographs of the product.",
                source_position=2,
            ),
        ],
    )

    prompt = build_answer_from_plan_prompt(
        question="  What should I provide?  ",
        plan=plan,
    )

    assert "Context status: sufficient" in prompt
    assert "- Provide the order number. [Source 1]" in prompt
    assert "- Provide photographs of the product. [Source 2]" in prompt
    assert "Question:\nWhat should I provide?" in prompt


def test_build_answer_from_plan_prompt_handles_insufficient_context() -> None:
    plan = AnswerPlan(
        has_sufficient_context=False,
        facts=[],
    )

    prompt = build_answer_from_plan_prompt(
        question="What information is required?",
        plan=plan,
    )

    assert "Context status: insufficient" in prompt
    assert "No directly relevant facts were found." in prompt
