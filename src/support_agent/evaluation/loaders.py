from pathlib import Path

import yaml

from support_agent.evaluation.schemas import (
    AgentEvaluationDataset,
    GenerationEvaluationDataset,
    RetrievalEvaluationDataset,
)


class InvalidEvaluationDatasetError(ValueError):
    pass


def _load_evaluation_data(
    path: Path,
) -> dict[str, object]:
    raw_text = path.read_text(encoding="utf-8")

    try:
        data = yaml.safe_load(raw_text)
    except yaml.YAMLError as error:
        raise InvalidEvaluationDatasetError(
            "Evaluation dataset contains invalid YAML."
        ) from error

    if not isinstance(data, dict):
        raise InvalidEvaluationDatasetError(
            "Evaluation dataset must be a YAML mapping."
        )

    return data


def load_retrieval_evaluation_dataset(
    path: Path,
) -> RetrievalEvaluationDataset:
    data = _load_evaluation_data(path)

    return RetrievalEvaluationDataset.model_validate(data)


def load_generation_evaluation_dataset(
    path: Path,
) -> GenerationEvaluationDataset:
    data = _load_evaluation_data(path)

    return GenerationEvaluationDataset.model_validate(data)


def load_agent_evaluation_dataset(
    path: Path,
) -> AgentEvaluationDataset:
    data = _load_evaluation_data(path)

    return AgentEvaluationDataset.model_validate(data)
