from collections.abc import Mapping
from datetime import date

from ..schema import StockPredictionInput
from .validate_stock_price_input import validate_stock_price_input


def validate_stock_prediction_input(data: Mapping[str, object]) -> StockPredictionInput:
    """Validate the stock and calendar date for a closing-price forecast."""

    if not isinstance(data, Mapping):
        raise ValueError("stock prediction input must be an object")
    stock = validate_stock_price_input(data)
    target_date = data.get("target_date")
    message = "target_date must be a date in YYYY-MM-DD format"
    if not isinstance(target_date, str):
        raise ValueError(message)
    try:
        parsed_date = date.fromisoformat(target_date)
    except ValueError as error:
        raise ValueError(message) from error
    if parsed_date.isoformat() != target_date:
        raise ValueError(message)
    return {**stock, "target_date": target_date}
