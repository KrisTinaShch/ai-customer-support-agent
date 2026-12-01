from pathlib import Path

import yaml

from support_agent.evaluation.schemas import RetrievalEvaluationDataset


class InvalidEvaluationDatasetError(ValueError):
    pass


def load_retrieval_evaluation_dataset(
    path: Path,
) -> RetrievalEvaluationDataset:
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

    return RetrievalEvaluationDataset.model_validate(data)
