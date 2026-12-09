import re

ORDER_NUMBER_PATTERN = re.compile(
    r"\bDEMO-\d{4}\b",
    flags=re.IGNORECASE,
)


def extract_order_number(message: str) -> str | None:
    match = ORDER_NUMBER_PATTERN.search(message)

    if match is None:
        return None

    return match.group(0).upper()
