from collections.abc import Mapping

from ._required_text import _required_text


def _currency_code(data: Mapping[str, object]) -> str:
    currency = _required_text(data, "currency")
    if len(currency) != 3 or not currency.isascii() or not currency.isalpha():
        raise ValueError("currency must be a three-letter code")
    return currency
