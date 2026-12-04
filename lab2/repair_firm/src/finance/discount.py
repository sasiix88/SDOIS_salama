"""A percent off, valid until a date."""

from __future__ import annotations

from datetime import date


class Discount:
    """A discount code the firm can hand out."""

    def __init__(self, code: str, percent: float, valid_until: date, min_total: float) -> None:
        self.code = code
        self.percent = percent
        self.valid_until = valid_until
        self.min_total = min_total

    def applies_to(self, total: float, today: date) -> bool:
        """True when the total is big enough and the code is still valid."""
        return total >= self.min_total and today <= self.valid_until

    def effective_percent(self) -> float:
        """The percent, capped at 100."""
        return min(self.percent, 100.0)
