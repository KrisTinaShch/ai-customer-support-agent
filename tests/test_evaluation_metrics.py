import pytest

from support_agent.evaluation.metrics import (
    hit_rate_at_k,
    recall_at_k,
    reciprocal_rank_at_k,
)


@pytest.mark.parametrize(
    (
        "retrieved_chunk_ids",
        "relevant_chunk_ids",
        "k",
        "expected_recall",
    ),
    [
        (
            ["relevant-a", "wrong", "relevant-b"],
            ["relevant-a", "relevant-b"],
            1,
            0.5,
        ),
        (
            ["relevant-a", "wrong", "relevant-b"],
            ["relevant-a", "relevant-b"],
            2,
            0.5,
        ),
        (
            ["relevant-a", "wrong", "relevant-b"],
            ["relevant-a", "relevant-b"],
            3,
            1.0,
        ),
        (
            ["wrong-a", "wrong-b"],
            ["relevant-a"],
            2,
            0.0,
        ),
        (
            ["relevant-a"],
            ["relevant-a"],
            3,
            1.0,
        ),
    ],
)
def test_recall_at_k(
    retrieved_chunk_ids: list[str],
    relevant_chunk_ids: list[str],
    k: int,
    expected_recall: float,
) -> None:
    result = recall_at_k(
        retrieved_chunk_ids=retrieved_chunk_ids,
        relevant_chunk_ids=relevant_chunk_ids,
        k=k,
    )

    assert result == pytest.approx(expected_recall)


@pytest.mark.parametrize("k", [0, -1])
def test_recall_at_k_rejects_non_positive_k(k: int) -> None:
    with pytest.raises(
        ValueError,
        match="K must be greater than zero",
    ):
        recall_at_k(
            retrieved_chunk_ids=["chunk-a"],
            relevant_chunk_ids=["chunk-a"],
            k=k,
        )


def test_recall_at_k_rejects_empty_relevant_ids() -> None:
    with pytest.raises(
        ValueError,
        match="Relevant chunk IDs must not be empty",
    ):
        recall_at_k(
            retrieved_chunk_ids=["chunk-a"],
            relevant_chunk_ids=[],
            k=1,
        )


@pytest.mark.parametrize(
    (
        "retrieved_chunk_ids",
        "relevant_chunk_ids",
        "k",
        "expected_rank",
    ),
    [
        (
            ["correct", "wrong"],
            ["correct"],
            2,
            1.0,
        ),
        (
            ["wrong", "correct"],
            ["correct"],
            2,
            0.5,
        ),
        (
            ["wrong-a", "wrong-b", "wrong-c", "correct"],
            ["correct"],
            4,
            0.25,
        ),
        (
            ["wrong", "correct"],
            ["correct"],
            1,
            0.0,
        ),
        (
            ["wrong-a", "wrong-b"],
            ["correct"],
            2,
            0.0,
        ),
        (
            ["wrong", "correct-b", "correct-a"],
            ["correct-a", "correct-b"],
            3,
            0.5,
        ),
    ],
)
def test_reciprocal_rank_at_k(
    retrieved_chunk_ids: list[str],
    relevant_chunk_ids: list[str],
    k: int,
    expected_rank: float,
) -> None:
    result = reciprocal_rank_at_k(
        retrieved_chunk_ids=retrieved_chunk_ids,
        relevant_chunk_ids=relevant_chunk_ids,
        k=k,
    )

    assert result == pytest.approx(expected_rank)


@pytest.mark.parametrize("k", [0, -1])
def test_reciprocal_rank_at_k_rejects_non_positive_k(
    k: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="K must be greater than zero",
    ):
        reciprocal_rank_at_k(
            retrieved_chunk_ids=["correct"],
            relevant_chunk_ids=["correct"],
            k=k,
        )


def test_reciprocal_rank_at_k_rejects_empty_relevant_ids() -> None:
    with pytest.raises(
        ValueError,
        match="Relevant chunk IDs must not be empty",
    ):
        reciprocal_rank_at_k(
            retrieved_chunk_ids=["chunk-a"],
            relevant_chunk_ids=[],
            k=1,
        )


@pytest.mark.parametrize(
    (
        "retrieved_chunk_ids",
        "relevant_chunk_ids",
        "k",
        "expected_hit_rate",
    ),
    [
        (
            ["correct", "wrong"],
            ["correct"],
            1,
            1.0,
        ),
        (
            ["wrong", "correct"],
            ["correct"],
            2,
            1.0,
        ),
        (
            ["wrong", "correct"],
            ["correct"],
            1,
            0.0,
        ),
        (
            ["wrong-a", "wrong-b"],
            ["correct"],
            2,
            0.0,
        ),
        (
            ["wrong", "correct-b"],
            ["correct-a", "correct-b"],
            2,
            1.0,
        ),
    ],
)
def test_hit_rate_at_k(
    retrieved_chunk_ids: list[str],
    relevant_chunk_ids: list[str],
    k: int,
    expected_hit_rate: float,
) -> None:
    result = hit_rate_at_k(
        retrieved_chunk_ids=retrieved_chunk_ids,
        relevant_chunk_ids=relevant_chunk_ids,
        k=k,
    )

    assert result == pytest.approx(expected_hit_rate)


@pytest.mark.parametrize("k", [0, -1])
def test_hit_rate_at_k_rejects_non_positive_k(k: int) -> None:
    with pytest.raises(
        ValueError,
        match="K must be greater than zero",
    ):
        hit_rate_at_k(
            retrieved_chunk_ids=["correct"],
            relevant_chunk_ids=["correct"],
            k=k,
        )


def test_hit_rate_at_k_rejects_empty_relevant_ids() -> None:
    with pytest.raises(
        ValueError,
        match="Relevant chunk IDs must not be empty",
    ):
        hit_rate_at_k(
            retrieved_chunk_ids=["chunk-a"],
            relevant_chunk_ids=[],
            k=1,
        )
