from collections.abc import Sequence

from support_agent.evaluation.schemas import RetrievalEvaluationDataset
from support_agent.rag.schemas import KnowledgeChunk


class InvalidEvaluationReferenceError(ValueError):
    pass


def validate_retrieval_evaluation_references(
    dataset: RetrievalEvaluationDataset,
    chunks: Sequence[KnowledgeChunk],
) -> None:
    chunks_by_id = {chunk.chunk_id: chunk for chunk in chunks}

    missing_references: list[str] = []
    language_mismatches: list[str] = []

    for question in dataset.questions:
        for chunk_id in question.relevant_chunk_ids:
            chunk = chunks_by_id.get(chunk_id)

            if chunk is None:
                missing_references.append(f"{question.question_id}: {chunk_id}")
                continue

            if chunk.language != question.language:
                language_mismatches.append(f"{question.question_id}: {chunk_id}")
    if missing_references:
        formatted_references = ", ".join(sorted(missing_references))

        raise InvalidEvaluationReferenceError(
            f"Evaluation dataset references unknown chunks: {formatted_references}"
        )

    if language_mismatches:
        formatted_references = ", ".join(sorted(language_mismatches))

        raise InvalidEvaluationReferenceError(
            "Evaluation question and relevant chunk languages do not match: "
            f"{formatted_references}"
        )
