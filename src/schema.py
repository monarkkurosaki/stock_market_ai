"""JSON-compatible schema classes for the stock research agent."""

from typing import NotRequired, TypedDict


class ResearchRequest(TypedDict):
    """A question about a single stock."""

    symbol: str
    question: str
    exchange: NotRequired[str]


class StockPriceInput(TypedDict):
    """The ticker and optional exchange to look up."""

    symbol: str
    exchange: NotRequired[str]


class StockQuote(TypedDict):
    """A provider quote with an ISO 8601 timestamp that includes a timezone."""

    symbol: str
    price: float
    currency: str
    as_of: str
    source: str


class StockPredictionInput(StockPriceInput):
    """Request the closing price forecast for a trading date (YYYY-MM-DD)."""

    target_date: str


class StockPredictionOutput(StockPredictionInput):
    """A closing price forecast with a model identifier and a data cutoff.

    The as_of field is the cutoff for data used by the prediction, expressed as
    an ISO 8601 timestamp with a timezone.
    """

    predicted_close: float
    currency: str
    as_of: str
    model: str


class ResearchSource(TypedDict):
    """A reference used to support the report."""

    title: str
    url: str


class ResearchReport(TypedDict):
    """The agent's answer, supporting evidence, and relevant limitations."""

    symbol: str
    summary: str
    quote: StockQuote | None
    findings: list[str]
    limitations: list[str]
    sources: list[ResearchSource]
