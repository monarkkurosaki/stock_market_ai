from collections.abc import Mapping

from ..schema import ResearchRequest
from ._required_text import _required_text
from .validate_stock_price_input import validate_stock_price_input


def validate_research_request(data: Mapping[str, object]) -> ResearchRequest:
    """Validate a ticker, optional exchange, and research question."""

    if not isinstance(data, Mapping):
        raise ValueError("research request must be an object")
    return {
        **validate_stock_price_input(data),
        "question": _required_text(data, "question"),
    }
