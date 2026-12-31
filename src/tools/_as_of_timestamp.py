from collections.abc import Mapping
from datetime import datetime

from ._required_text import _required_text


def _as_of_timestamp(data: Mapping[str, object]) -> str:
    as_of = _required_text(data, "as_of")
    message = "as_of must be an ISO 8601 timestamp with a timezone"
    try:
        timestamp = datetime.fromisoformat(as_of)
    except ValueError as error:
        raise ValueError(message) from error
    if timestamp.tzinfo is None:
        raise ValueError(message)
    return as_of
