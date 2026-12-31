from collections.abc import Mapping

from ..schema import StockQuote
from ._as_of_timestamp import _as_of_timestamp
from ._currency_code import _currency_code
from ._positive_price import _positive_price
from ._required_text import _required_text


def validate_stock_price_output(data: Mapping[str, object]) -> StockQuote:
    """Validate a quote before returning it from the stock price tool."""

    if not isinstance(data, Mapping):
        raise ValueError("stock price output must be an object")
    price = _positive_price(data, "price")
    currency = _currency_code(data)
    as_of = _as_of_timestamp(data)

    return {
        "symbol": _required_text(data, "symbol"),
        "price": price,
        "currency": currency,
        "as_of": as_of,
        "source": _required_text(data, "source"),
    }
