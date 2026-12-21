from unittest.mock import Mock

import pytest

from support_agent.llm.citations import (
    InvalidCitationError,
    MissingCitationError,
    resolve_citations,
)
from support_agent.rag.schemas import KnowledgeChunk


def test_resolve_citations_maps_sources_and_removes_duplicates() -> None:
    chunks = [
        Mock(spec=KnowledgeChunk),
        Mock(spec=KnowledgeChunk),
        Mock(spec=KnowledgeChunk),
    ]

    cited_sources = resolve_citations(
        answer=(
            "Return the product within 14 days [Source 2]. "
            "The refund takes 5–7 days [Source 1]. "
            "The return conditions still apply [Source 2]."
        ),
        chunks=chunks,
    )

    assert [source.position for source in cited_sources] == [2, 1]

    assert cited_sources[0].chunk is chunks[1]
    assert cited_sources[1].chunk is chunks[0]


def test_resolve_citations_is_case_insensitive() -> None:
    chunk = Mock(spec=KnowledgeChunk)

    cited_sources = resolve_citations(
        answer="Answer based on the document [source 1].",
        chunks=[chunk],
    )

    assert len(cited_sources) == 1
    assert cited_sources[0].position == 1
    assert cited_sources[0].chunk is chunk


def test_resolve_citations_rejects_missing_citations() -> None:
    with pytest.raises(
        MissingCitationError,
        match="does not contain source citations",
    ):
        resolve_citations(
            answer="Answer without a citation.",
            chunks=[Mock(spec=KnowledgeChunk)],
        )


@pytest.mark.parametrize(
    ("answer", "invalid_position"),
    [
        ("Invalid lower position [Source 0].", 0),
        ("Invalid upper position [Source 4].", 4),
    ],
)
def test_resolve_citations_rejects_invalid_position(
    answer: str,
    invalid_position: int,
) -> None:
    chunks = [
        Mock(spec=KnowledgeChunk),
        Mock(spec=KnowledgeChunk),
        Mock(spec=KnowledgeChunk),
    ]

    with pytest.raises(
        InvalidCitationError,
        match=f"Source {invalid_position}",
    ):
        resolve_citations(
            answer=answer,
            chunks=chunks,
        )


@pytest.mark.parametrize(
    "answer",
    [
        "Invalid negative label [Source -3].",
        "Invalid text label [Source three].",
        "Invalid decimal label [Source 1.5].",
    ],
)
def test_resolve_citations_rejects_malformed_label(answer: str) -> None:
    with pytest.raises(
        InvalidCitationError,
        match="invalid source label",
    ):
        resolve_citations(
            answer=answer,
            chunks=[Mock(spec=KnowledgeChunk)],
        )


def test_resolve_citations_rejects_source_outside_answer_plan() -> None:
    with pytest.raises(
        InvalidCitationError,
        match="not selected for the answer plan",
    ):
        resolve_citations(
            answer="Extra detail [Source 2].",
            chunks=[
                Mock(spec=KnowledgeChunk),
                Mock(spec=KnowledgeChunk),
            ],
            allowed_positions={1},
        )
