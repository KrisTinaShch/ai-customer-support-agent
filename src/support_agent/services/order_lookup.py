from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from support_agent.repositories.order import get_order_by_number
from support_agent.schemas.order import OrderResponse
from support_agent.services.order_rules import can_cancel_order


class OrderLookupService:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self.session_factory = session_factory

    async def get_order(
        self,
        order_number: str,
    ) -> OrderResponse | None:
        async with self.session_factory() as session:
            order = await get_order_by_number(
                session,
                order_number,
            )

        if order is None:
            return None

        return OrderResponse(
            order_number=order.order_number,
            status=order.status,
            can_be_canceled=can_cancel_order(order.status),
        )
