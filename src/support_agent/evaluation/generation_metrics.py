from math import sqrt
from collections.abc import Collection, Sequence


def citation_precision(
    cited_chunk_ids: Collection[str],
    relevant_chunk_ids: Collection[str],
) -> float:
    cited_ids = set(cited_chunk_ids)
    relevant_ids = set(relevant_chunk_ids)

    if not relevant_ids:
        raise ValueError("Relevant chunk IDs must not be empty.")

    if not cited_ids:
        return 0.0

    correct_citations = cited_ids & relevant_ids

    return len(correct_citations) / len(cited_ids)


def citation_recall(
    cited_chunk_ids: Collection[str],
    relevant_chunk_ids: Collection[str],
) -> float:
    cited_ids = set(cited_chunk_ids)
    relevant_ids = set(relevant_chunk_ids)

    if not relevant_ids:
        raise ValueError("Relevant chunk IDs must not be empty.")

    correct_citations = cited_ids & relevant_ids

    return len(correct_citations) / len(relevant_ids)

def cosine_similarity(
    first_vector: Sequence[float],
    second_vector: Sequence[float],
) -> float:
    if not first_vector or not second_vector:
        raise ValueError("Vectors must not be empty.")

    if len(first_vector) != len(second_vector):
        raise ValueError("Vectors must have the same length.")

    first_norm = sqrt(
        sum(value**2 for value in first_vector)
    )
    second_norm = sqrt(
        sum(value**2 for value in second_vector)
    )

    if first_norm == 0.0 or second_norm == 0.0:
        raise ValueError("Vectors must not have zero length.")

    dot_product = sum(
        first_value * second_value
        for first_value, second_value in zip(
            first_vector,
            second_vector,
            strict=True,
        )
    )

    return dot_product / (first_norm * second_norm)