from collections.abc import Mapping

from ..schema import ResearchReport
from ._required_text import _required_text
from ._text_list import _text_list
from .validate_research_source import validate_research_source
from .validate_stock_price_output import validate_stock_price_output


def validate_research_report(data: Mapping[str, object]) -> ResearchReport:
    """Validate a report and its nested quote and source records."""

    if not isinstance(data, Mapping):
        raise ValueError("research report must be an object")
    if "quote" not in data:
        raise ValueError("quote is required and can be null")
    quote = data["quote"]
    if quote is not None and not isinstance(quote, Mapping):
        raise ValueError("quote must be an object or null")
    sources = data.get("sources")
    if not isinstance(sources, list):
        raise ValueError("sources must be a list of research sources")
    return {
        "symbol": _required_text(data, "symbol"),
        "summary": _required_text(data, "summary"),
        "quote": validate_stock_price_output(quote) if quote is not None else None,
        "findings": _text_list(data, "findings"),
        "limitations": _text_list(data, "limitations"),
        "sources": [validate_research_source(source) for source in sources],
    }
