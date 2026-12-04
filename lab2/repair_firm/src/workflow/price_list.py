"""Prices the firm charges for labor and services."""

from __future__ import annotations

from datetime import date


class PriceList:
    """Labor rates and service fees valid from a date."""

    def __init__(self, valid_from: date, labor_rates: dict[str, float],
                 service_fees: dict[str, float]) -> None:
        self.valid_from = valid_from
        self.labor_rates = labor_rates
        self.service_fees = service_fees

    def labor_cost(self, specialization: str, hours: float) -> float:
        """Labor cost for one specialization."""
        rate = self.labor_rates.get(specialization, 0.0)
        return round(rate * hours, 2)

    def service_fee(self, service_name: str) -> float:
        """Fixed fee for a named service."""
        return self.service_fees.get(service_name, 0.0)

    def is_current(self, today: date) -> bool:
        """True when the list is in force."""
        return today >= self.valid_from
