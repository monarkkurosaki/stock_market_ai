from collections.abc import Callable

from ..schema import ResearchReport, ResearchRequest
from .validate_research_report import validate_research_report
from .validate_research_request import validate_research_request


def make_stock_research_tool(
    research_backend: Callable[[ResearchRequest], ResearchReport],
) -> Callable[[ResearchRequest], ResearchReport]:
    """Bind a research backend to the stock research tool."""

    def research_stock(request: ResearchRequest) -> ResearchReport:
        """Answer a question about a ticker and its optional exchange."""
        validated_request = validate_research_request(request)
        report = research_backend(validated_request)
        return validate_research_report(report)

    return research_stock
