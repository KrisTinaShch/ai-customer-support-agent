import re
from collections.abc import Sequence
from dataclasses import dataclass

from support_agent.rag.schemas import KnowledgeChunk

CITATION_PATTERN = re.compile(
    r"\[Source\s+(\d+)\]",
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
) -> tuple[CitedSource, ...]:
    citation_positions = [int(match) for match in CITATION_PATTERN.findall(answer)]

    if not citation_positions:
        raise MissingCitationError(
            "Generated answer does not contain source citations."
        )

    cited_sources: list[CitedSource] = []
    seen_positions: set[int] = set()

    for position in citation_positions:
        if position < 1 or position > len(chunks):
            raise InvalidCitationError(
                f"Generated answer references Source {position}, "
                f"but only {len(chunks)} sources were provided."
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
