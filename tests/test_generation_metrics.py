import pytest

from support_agent.evaluation.generation_metrics import (
    citation_precision,
    citation_recall,
)


@pytest.mark.parametrize(
    (
        "cited_chunk_ids",
        "relevant_chunk_ids",
        "expected_precision",
        "expected_recall",
    ),
    [
        (
            ["correct"],
            ["correct"],
            1.0,
            1.0,
        ),
        (
            ["correct", "wrong"],
            ["correct"],
            0.5,
            1.0,
        ),
        (
            ["correct-a"],
            ["correct-a", "correct-b"],
            1.0,
            0.5,
        ),
        (
            ["wrong"],
            ["correct"],
            0.0,
            0.0,
        ),
        (
            [],
            ["correct"],
            0.0,
            0.0,
        ),
    ],
)
def test_citation_metrics(
    cited_chunk_ids: list[str],
    relevant_chunk_ids: list[str],
    expected_precision: float,
    expected_recall: float,
) -> None:
    precision = citation_precision(
        cited_chunk_ids=cited_chunk_ids,
        relevant_chunk_ids=relevant_chunk_ids,
    )
    recall = citation_recall(
        cited_chunk_ids=cited_chunk_ids,
        relevant_chunk_ids=relevant_chunk_ids,
    )

    assert precision == pytest.approx(expected_precision)
    assert recall == pytest.approx(expected_recall)


@pytest.mark.parametrize(
    "metric",
    [
        citation_precision,
        citation_recall,
    ],
)
def test_citation_metrics_reject_empty_relevant_ids(metric) -> None:
    with pytest.raises(
        ValueError,
        match="Relevant chunk IDs must not be empty",
    ):
        metric(
            cited_chunk_ids=["chunk-a"],
            relevant_chunk_ids=[],
        )
