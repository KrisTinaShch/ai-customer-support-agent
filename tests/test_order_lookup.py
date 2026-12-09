import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

import support_agent.services.order_lookup as order_lookup_module
from support_agent.models.order import Order
from support_agent.schemas.order import OrderStatus
from support_agent.services.order_lookup import OrderLookupService


def build_session_factory() -> tuple[MagicMock, AsyncMock, MagicMock]:
    session = AsyncMock(spec=AsyncSession)
    session_context = MagicMock()
    session_context.__aenter__ = AsyncMock(return_value=session)
    session_context.__aexit__ = AsyncMock(return_value=None)
    session_factory = MagicMock(return_value=session_context)

    return session_factory, session, session_context


def test_get_order_returns_order_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    order = Order(
        order_number="DEMO-1001",
        customer_email="maria.demo@example.com",
        status=OrderStatus.PENDING,
        total_amount=Decimal("89.90"),
        currency="EUR",
    )
    find_order = AsyncMock(return_value=order)
    session_factory, session, session_context = build_session_factory()
    service = OrderLookupService(session_factory)

    monkeypatch.setattr(
        order_lookup_module,
        "get_order_by_number",
        find_order,
    )

    result = asyncio.run(service.get_order("DEMO-1001"))

    assert result is not None
    assert result.order_number == "DEMO-1001"
    assert result.status is OrderStatus.PENDING
    assert result.can_be_canceled is True
    find_order.assert_awaited_once_with(session, "DEMO-1001")
    session_context.__aexit__.assert_awaited_once()


def test_get_order_returns_none_when_order_does_not_exist(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    find_order = AsyncMock(return_value=None)
    session_factory, session, session_context = build_session_factory()
    service = OrderLookupService(session_factory)

    monkeypatch.setattr(
        order_lookup_module,
        "get_order_by_number",
        find_order,
    )

    result = asyncio.run(service.get_order("DEMO-9999"))

    assert result is None
    find_order.assert_awaited_once_with(session, "DEMO-9999")
    session_context.__aexit__.assert_awaited_once()
