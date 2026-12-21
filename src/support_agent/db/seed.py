import argparse
import asyncio
from decimal import Decimal

from sqlalchemy import select

from support_agent.db.product_seed import seed_products
from support_agent.db.session import async_session_factory, engine
from support_agent.models.order import Order
from support_agent.schemas.order import OrderStatus

DEMO_ORDERS = [
    {
        "order_number": "DEMO-1001",
        "customer_email": "maria.demo@example.com",
        "status": OrderStatus.PENDING,
        "total_amount": Decimal("89.90"),
        "currency": "EUR",
    },
    {
        "order_number": "DEMO-1002",
        "customer_email": "maria.demo@example.com",
        "status": OrderStatus.PROCESSING,
        "total_amount": Decimal("249.00"),
        "currency": "EUR",
    },
    {
        "order_number": "DEMO-1003",
        "customer_email": "nikolay.demo@example.com",
        "status": OrderStatus.SHIPPED,
        "total_amount": Decimal("1599.00"),
        "currency": "EUR",
    },
    {
        "order_number": "DEMO-1004",
        "customer_email": "elena.demo@example.com",
        "status": OrderStatus.DELIVERED,
        "total_amount": Decimal("79.50"),
        "currency": "EUR",
    },
    {
        "order_number": "DEMO-1005",
        "customer_email": "georgi.demo@example.com",
        "status": OrderStatus.CANCELED,
        "total_amount": Decimal("310.00"),
        "currency": "EUR",
    },
]


async def seed_orders(*, reset_existing: bool = False) -> None:
    async with async_session_factory() as session:
        result = await session.scalars(select(Order))
        existing_orders = {order.order_number: order for order in result}

        new_orders: list[Order] = []
        reset_count = 0

        for order_data in DEMO_ORDERS:
            order_number = order_data["order_number"]
            existing_order = existing_orders.get(order_number)

            if existing_order is None:
                new_orders.append(Order(**order_data))
                continue

            if reset_existing:
                for field_name, value in order_data.items():
                    setattr(existing_order, field_name, value)

                reset_count += 1

        if not new_orders and not reset_count:
            print("Demo orders already exist.")
            return

        session.add_all(new_orders)
        await session.commit()

        if new_orders:
            print(f"Added {len(new_orders)} demo orders.")

        if reset_count:
            print(f"Reset {reset_count} demo orders.")


async def seed_demo_data(*, reset_orders: bool = False) -> None:
    try:
        await seed_orders(reset_existing=reset_orders)

        added_count, updated_count = await seed_products()
        print(
            "Product catalog synchronized: "
            f"{added_count} added, {updated_count} updated."
        )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Seed the demo product catalog and orders.",
    )
    parser.add_argument(
        "--reset-orders",
        action="store_true",
        help="Restore demo orders to their original statuses and values.",
    )
    arguments = parser.parse_args()

    asyncio.run(
        seed_demo_data(
            reset_orders=arguments.reset_orders,
        )
    )
