from collections.abc import Mapping

from ..schema import StockPredictionOutput
from ._as_of_timestamp import _as_of_timestamp
from ._currency_code import _currency_code
from ._positive_price import _positive_price
from ._required_text import _required_text
from .validate_stock_prediction_input import validate_stock_prediction_input


def validate_stock_prediction_output(data: Mapping[str, object]) -> StockPredictionOutput:
    """Validate the forecast, model identifier, and data cutoff."""

    if not isinstance(data, Mapping):
        raise ValueError("stock prediction output must be an object")
    return {
        **validate_stock_prediction_input(data),
        "predicted_close": _positive_price(data, "predicted_close"),
        "currency": _currency_code(data),
        "as_of": _as_of_timestamp(data),
        "model": _required_text(data, "model"),
    }
