from collections.abc import Callable, Mapping

from ..schema import StockPriceInput, StockQuote
from .validate_stock_price_input import validate_stock_price_input
from .validate_stock_price_output import validate_stock_price_output


def make_stock_price_tool(
    fetch_quote: Callable[[StockPriceInput], Mapping[str, object]],
) -> Callable[[StockPriceInput], StockQuote]:
    """Bind a quote provider that returns fields in the StockQuote format."""

    def get_stock_price(request: StockPriceInput) -> StockQuote:
        """Look up a stock price by ticker and optional exchange."""
        validated_request = validate_stock_price_input(request)
        quote = fetch_quote(validated_request)
        return validate_stock_price_output(quote)

    return get_stock_price
