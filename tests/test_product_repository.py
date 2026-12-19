import asyncio
from unittest.mock import AsyncMock, Mock

from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.asyncio import AsyncSession

from support_agent.rag.schemas import DocumentLanguage
from support_agent.repositories.product import search_products


def test_product_search_matches_translations_in_any_language() -> None:
    session = AsyncMock(spec=AsyncSession)
    query_result = Mock()
    query_result.tuples.return_value = []
    session.execute.return_value = query_result

    result = asyncio.run(
        search_products(
            session,
            "Luma M4 Mirrorless Camera",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    statement = session.execute.await_args.args[0]
    compiled_statement = str(
        statement.compile(
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True},
        )
    )

    assert result == []
    assert "EXISTS (SELECT 1" in compiled_statement
    assert "product_translations.name ILIKE" in compiled_statement
    assert "product_translations.language = 'bg'" in compiled_statement
