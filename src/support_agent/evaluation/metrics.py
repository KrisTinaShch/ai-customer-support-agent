from collections.abc import Collection, Sequence


def recall_at_k(
    retrieved_chunk_ids: Sequence[str],
    relevant_chunk_ids: Collection[str],
    k: int,
) -> float:
    if k < 1:
        raise ValueError("K must be greater than zero.")

    relevant_ids = set(relevant_chunk_ids)

    if not relevant_ids:
        raise ValueError("Relevant chunk IDs must not be empty.")

    retrieved_at_k = set(retrieved_chunk_ids[:k])
    found_relevant_ids = retrieved_at_k & relevant_ids

    return len(found_relevant_ids) / len(relevant_ids)


def reciprocal_rank_at_k(
    retrieved_chunk_ids: Sequence[str],
    relevant_chunk_ids: Collection[str],
    k: int,
) -> float:
    if k < 1:
        raise ValueError("K must be greater than zero.")

    relevant_ids = set(relevant_chunk_ids)

    if not relevant_ids:
        raise ValueError("Relevant chunk IDs must not be empty.")

    for rank, chunk_id in enumerate(
        retrieved_chunk_ids[:k],
        start=1,
    ):
        if chunk_id in relevant_ids:
            return 1 / rank

    return 0.0


def hit_rate_at_k(
    retrieved_chunk_ids: Sequence[str],
    relevant_chunk_ids: Collection[str],
    k: int,
) -> float:
    if k < 1:
        raise ValueError("K must be greater than zero.")

    relevant_ids = set(relevant_chunk_ids)

    if not relevant_ids:
        raise ValueError("Relevant chunk IDs must not be empty.")

    retrieved_at_k = set(retrieved_chunk_ids[:k])
    found_relevant_ids = retrieved_at_k & relevant_ids

    if found_relevant_ids:
        return 1.0

    return 0.0
