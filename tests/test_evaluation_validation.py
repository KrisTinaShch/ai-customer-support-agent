from datetime import date
from pathlib import Path

import pytest

from support_agent.evaluation.loaders import (
    load_retrieval_evaluation_dataset,
)
from support_agent.evaluation.schemas import (
    RetrievalEvaluationDataset,
    RetrievalEvaluationQuestion,
)
from support_agent.evaluation.validation import (
    InvalidEvaluationReferenceError,
    validate_retrieval_evaluation_references,
)
from support_agent.rag.chunking import chunk_markdown_document
from support_agent.rag.loaders import load_knowledge_base
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)


def _make_dataset(
    language: DocumentLanguage,
    relevant_chunk_id: str,
) -> RetrievalEvaluationDataset:
    question = RetrievalEvaluationQuestion(
        question_id="test-question",
        language=language,
        query="Test query",
        relevant_chunk_ids=[relevant_chunk_id],
    )

    return RetrievalEvaluationDataset(
        version="1.0",
        questions=[question],
    )


def _make_chunk(
    chunk_id: str,
    language: DocumentLanguage,
) -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_id="test-document",
        source_id="test-source",
        language=language,
        category=DocumentCategory.POLICY,
        document_title="Test document",
        section_title="Test section",
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content="Test content",
        source_path=Path("test-document.md"),
    )


def test_project_evaluation_references_are_valid() -> None:
    dataset = load_retrieval_evaluation_dataset(
        Path("evaluation/retrieval_questions.yaml")
    )
    documents = load_knowledge_base(Path("knowledge_base"))
    chunks = [
        chunk for document in documents for chunk in chunk_markdown_document(document)
    ]

    validate_retrieval_evaluation_references(dataset, chunks)


def test_validation_rejects_unknown_chunk_reference() -> None:
    dataset = _make_dataset(
        language=DocumentLanguage.ENGLISH,
        relevant_chunk_id="missing-document:0",
    )

    with pytest.raises(
        InvalidEvaluationReferenceError,
        match="unknown chunks",
    ):
        validate_retrieval_evaluation_references(dataset, chunks=[])


def test_validation_rejects_language_mismatch() -> None:
    dataset = _make_dataset(
        language=DocumentLanguage.ENGLISH,
        relevant_chunk_id="policy-bg:0",
    )
    chunks = [
        _make_chunk(
            chunk_id="policy-bg:0",
            language=DocumentLanguage.BULGARIAN,
        )
    ]

    with pytest.raises(
        InvalidEvaluationReferenceError,
        match="languages do not match",
    ):
        validate_retrieval_evaluation_references(dataset, chunks)
