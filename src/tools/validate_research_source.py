from collections.abc import Mapping

from ..schema import ResearchSource
from ._required_text import _required_text


def validate_research_source(data: Mapping[str, object]) -> ResearchSource:
    """Validate the fields of a reference used in a report."""

    if not isinstance(data, Mapping):
        raise ValueError("research source must be an object")
    return {"title": _required_text(data, "title"), "url": _required_text(data, "url")}
