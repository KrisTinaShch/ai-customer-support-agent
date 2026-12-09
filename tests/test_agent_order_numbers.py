import pytest

from support_agent.agent.order_numbers import extract_order_number


@pytest.mark.parametrize(
    ("message", "expected_order_number"),
    [
        ("Where is order DEMO-1001?", "DEMO-1001"),
        ("Cancel demo-1002", "DEMO-1002"),
        ("Cancel my order", None),
        ("Order DEMO-10012 has an invalid format", None),
    ],
)
def test_extract_order_number(
    message: str,
    expected_order_number: str | None,
) -> None:
    assert extract_order_number(message) == expected_order_number
