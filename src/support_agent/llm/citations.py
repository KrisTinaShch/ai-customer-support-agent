import re
from collections.abc import Collection, Sequence
from dataclasses import dataclass

from support_agent.rag.schemas import KnowledgeChunk

CITATION_PATTERN = re.compile(
    r"\[Source\s+([^\]]+)\]",
    flags=re.IGNORECASE,
)


class MissingCitationError(ValueError):
    pass


class InvalidCitationError(ValueError):
    pass


@dataclass(frozen=True)
class CitedSource:
    position: int
    chunk: KnowledgeChunk


def resolve_citations(
    *,
    answer: str,
    chunks: Sequence[KnowledgeChunk],
    allowed_positions: Collection[int] | None = None,
) -> tuple[CitedSource, ...]:
    citation_labels = CITATION_PATTERN.findall(answer)

    if not citation_labels:
        raise MissingCitationError(
            "Generated answer does not contain source citations."
        )

    cited_sources: list[CitedSource] = []
    seen_positions: set[int] = set()

    for label in citation_labels:
        if not label.isascii() or not label.isdigit():
            raise InvalidCitationError(
                f"Generated answer contains an invalid source label: [Source {label}]."
            )

        position = int(label)

        if position < 1 or position > len(chunks):
            raise InvalidCitationError(
                f"Generated answer references Source {position}, "
                f"but only {len(chunks)} sources were provided."
            )

        if allowed_positions is not None and position not in allowed_positions:
            raise InvalidCitationError(
                f"Generated answer references Source {position}, "
                "but that source was not selected for the answer plan."
            )

        if position in seen_positions:
            continue

        seen_positions.add(position)

        cited_sources.append(
            CitedSource(
                position=position,
                chunk=chunks[position - 1],
            )
        )

    return tuple(cited_sources)
