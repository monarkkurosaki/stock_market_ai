from collections.abc import Mapping

from ..schema import StockPriceInput
from ._required_text import _required_text


def validate_stock_price_input(data: Mapping[str, object]) -> StockPriceInput:
    """Validate the tool arguments before looking up a stock price."""

    if not isinstance(data, Mapping):
        raise ValueError("stock price input must be an object")
    result: StockPriceInput = {"symbol": _required_text(data, "symbol")}
    if "exchange" in data:
        result["exchange"] = _required_text(data, "exchange")
    return result
