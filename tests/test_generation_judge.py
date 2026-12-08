import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.evaluation.judge import (
    JUDGE_SYSTEM_PROMPT,
    GenerationJudge,
    InvalidJudgeResponseError,
)
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.services.rag_answer import AnswerGenerator


def _make_source() -> CitedSource:
    chunk = KnowledgeChunk(
        chunk_id="warranty-policy-bg:2",
        document_id="warranty-policy-bg",
        source_id="warranty-policy",
        language=DocumentLanguage.BULGARIAN,
        category=DocumentCategory.POLICY,
        document_title="Гаранция и ремонт",
        section_title="Подаване на гаранционна заявка",
        chunk_index=2,
        version="1.0",
        updated_at=date(2026, 11, 27),
        content=(
            "Предоставете номера на поръчката, модела и серийния номер на продукта."
        ),
        source_path=Path("warranty.bg.md"),
    )

    return CitedSource(
        position=1,
        chunk=chunk,
    )


def test_judge_prompt_keeps_faithfulness_and_completeness_separate() -> None:
    normalized_prompt = " ".join(JUDGE_SYSTEM_PROMPT.lower().split())

    assert "do not penalize missing information under faithfulness" in normalized_prompt
    assert "question and reference answer" in normalized_prompt
    assert "do not require extra details" in normalized_prompt
    assert "do not expand the completeness requirements" in normalized_prompt


def test_generation_judge_parses_valid_response() -> None:
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock(
        return_value="""
        {
          "faithfulness": {
            "score": 1.0,
            "reason": "All claims are supported."
          },
          "completeness": {
            "score": 0.5,
            "reason": "The serial number is missing."
          },
          "answer_relevance": {
            "score": 1.0,
            "reason": "The answer directly addresses the question."
          },
          "language_correctness": {
            "score": 1.0,
            "reason": "The answer is written in Bulgarian."
          }
        }
        """
    )

    judge = GenerationJudge(
        answer_generator=answer_generator,
    )

    result = asyncio.run(
        judge.evaluate(
            question="Какви данни трябва да предоставя?",
            expected_language=DocumentLanguage.BULGARIAN,
            reference_answer=(
                "Предоставете номера на поръчката, модела и серийния номер."
            ),
            generated_answer=("Предоставете номера на поръчката."),
            sources=[_make_source()],
        )
    )

    assert result.faithfulness.score == pytest.approx(1.0)
    assert result.completeness.score == pytest.approx(0.5)
    assert result.answer_relevance.score == pytest.approx(1.0)
    assert result.language_correctness.score == pytest.approx(1.0)

    answer_generator.generate.assert_awaited_once()

    call_arguments = answer_generator.generate.await_args.kwargs

    assert call_arguments["system_prompt"] == JUDGE_SYSTEM_PROMPT
    assert "Expected language: bg" in call_arguments["user_prompt"]
    assert "[Source 1]" in call_arguments["user_prompt"]
    assert "warranty" not in call_arguments["user_prompt"].lower()


def test_generation_judge_rejects_invalid_json() -> None:
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock(return_value="This is not JSON.")

    judge = GenerationJudge(
        answer_generator=answer_generator,
    )

    with pytest.raises(
        InvalidJudgeResponseError,
        match="returned invalid JSON",
    ):
        asyncio.run(
            judge.evaluate(
                question="Test question",
                expected_language=DocumentLanguage.ENGLISH,
                reference_answer="Reference answer",
                generated_answer="Generated answer",
                sources=[_make_source()],
            )
        )
