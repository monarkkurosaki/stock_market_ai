"""Stock tools and runtime validation functions."""

from .make_stock_prediction_tool import make_stock_prediction_tool
from .make_stock_price_tool import make_stock_price_tool
from .make_stock_research_tool import make_stock_research_tool
from .validate_research_report import validate_research_report
from .validate_research_request import validate_research_request
from .validate_research_source import validate_research_source
from .validate_stock_prediction_input import validate_stock_prediction_input
from .validate_stock_prediction_output import validate_stock_prediction_output
from .validate_stock_price_input import validate_stock_price_input
from .validate_stock_price_output import validate_stock_price_output

validate_stock_quote = validate_stock_price_output

__all__ = [
    "make_stock_prediction_tool",
    "make_stock_price_tool",
    "make_stock_research_tool",
    "validate_research_report",
    "validate_research_request",
    "validate_research_source",
    "validate_stock_prediction_input",
    "validate_stock_prediction_output",
    "validate_stock_price_input",
    "validate_stock_price_output",
    "validate_stock_quote",
]
