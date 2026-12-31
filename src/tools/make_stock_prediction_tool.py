from collections.abc import Callable

from ..schema import StockPredictionInput, StockPredictionOutput
from .validate_stock_prediction_input import validate_stock_prediction_input
from .validate_stock_prediction_output import validate_stock_prediction_output


def make_stock_prediction_tool(
    predict_close: Callable[[StockPredictionInput], StockPredictionOutput],
) -> Callable[[StockPredictionInput], StockPredictionOutput]:
    """Bind a prediction backend to the stock prediction tool."""

    def predict_stock(request: StockPredictionInput) -> StockPredictionOutput:
        """Predict the closing price for a ticker on the requested date."""
        validated_request = validate_stock_prediction_input(request)
        return validate_stock_prediction_output(predict_close(validated_request))

    return predict_stock
