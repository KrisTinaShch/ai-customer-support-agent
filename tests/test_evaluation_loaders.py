from pathlib import Path

import pytest
from pydantic import ValidationError

from support_agent.agent.schemas import AgentAction
from support_agent.evaluation.loaders import (
    InvalidEvaluationDatasetError,
    load_agent_evaluation_dataset,
    load_retrieval_evaluation_dataset,
)
from support_agent.rag.schemas import DocumentLanguage


def test_load_project_retrieval_evaluation_dataset() -> None:
    dataset = load_retrieval_evaluation_dataset(
        Path("evaluation/retrieval_questions.yaml")
    )

    assert dataset.version == "1.0"
    assert len(dataset.questions) == 20

    english_questions = [
        question
        for question in dataset.questions
        if question.language is DocumentLanguage.ENGLISH
    ]
    bulgarian_questions = [
        question
        for question in dataset.questions
        if question.language is DocumentLanguage.BULGARIAN
    ]

    assert len(english_questions) == 10
    assert len(bulgarian_questions) == 10


def test_load_project_agent_evaluation_dataset() -> None:
    dataset = load_agent_evaluation_dataset(Path("evaluation/agent_cases.yaml"))

    assert dataset.version == "1.1"
    assert len(dataset.cases) == 12
    assert {evaluation_case.expected_action for evaluation_case in dataset.cases} == {
        AgentAction.SEARCH_KNOWLEDGE,
        AgentAction.SEARCH_PRODUCTS,
        AgentAction.GET_ORDER,
        AgentAction.REQUEST_CANCELLATION,
        AgentAction.UNSUPPORTED,
    }


def test_load_retrieval_evaluation_dataset_rejects_invalid_yaml(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "invalid.yaml"
    dataset_path.write_text(
        "version: [",
        encoding="utf-8",
    )

    with pytest.raises(
        InvalidEvaluationDatasetError,
        match="Evaluation dataset contains invalid YAML",
    ):
        load_retrieval_evaluation_dataset(dataset_path)


def test_load_retrieval_evaluation_dataset_rejects_duplicate_ids(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "duplicates.yaml"
    dataset_path.write_text(
        """
version: "1.0"

questions:
  - question_id: repeated-question
    language: en
    query: First question
    relevant_chunk_ids:
      - "document-en:0"

  - question_id: repeated-question
    language: bg
    query: Втори въпрос
    relevant_chunk_ids:
      - "document-bg:0"
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValidationError,
        match="Question IDs must be unique",
    ):
        load_retrieval_evaluation_dataset(dataset_path)


def test_load_agent_evaluation_dataset_rejects_duplicate_ids(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "duplicate-agent-cases.yaml"
    dataset_path.write_text(
        """
version: "1.0"

cases:
  - case_id: repeated-case
    language: en
    message: Where is my order DEMO-1001?
    expected_action: get_order
    expected_order_number: DEMO-1001

  - case_id: repeated-case
    language: bg
    message: Какъв е срокът за връщане?
    expected_action: search_knowledge
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValidationError,
        match="Case IDs must be unique",
    ):
        load_agent_evaluation_dataset(dataset_path)
