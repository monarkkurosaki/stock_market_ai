from collections.abc import Mapping
from math import isfinite


def _positive_price(data: Mapping[str, object], field: str) -> float:
    value = data.get(field)
    message = f"{field} must be a positive, finite number"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(message)
    try:
        price = float(value)
    except OverflowError as error:
        raise ValueError(message) from error
    if not isfinite(price) or price <= 0:
        raise ValueError(message)
    return price
