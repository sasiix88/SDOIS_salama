"""Simple money records for one month."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .payment import Payment
    from .refund import Refund


class Bookkeeping:
    """The firm's ledger for one accounting period."""

    def __init__(self, period: str, tax_rate: float) -> None:
        self.period = period
        self.tax_rate = tax_rate
        self.ledger: list[tuple[str, float]] = []

    def record_entry(self, entry_type: str, amount: float) -> None:
        """Write one income or refund line into the ledger."""
        self.ledger.append((entry_type, amount))

    def record_payment(self, payment: Payment) -> None:
        """Log a client payment as income."""
        self.record_entry("income", payment.amount)

    def record_refund(self, refund: Refund) -> None:
        """Log an executed refund."""
        self.record_entry("refund", refund.amount)

    def monthly_revenue(self) -> float:
        """Sum of income minus refunds."""
        total = 0.0
        for entry_type, amount in self.ledger:
            if entry_type == "income":
                total += amount
            elif entry_type == "refund":
                total -= amount
        return round(total, 2)

    def taxable_amount(self) -> float:
        """Revenue after the tax rate is applied."""
        return round(self.monthly_revenue() * (1 - self.tax_rate / 100), 2)
