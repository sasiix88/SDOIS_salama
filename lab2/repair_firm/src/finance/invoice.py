"""The bill for one repair."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import EstimateExceededError, PaymentError

if TYPE_CHECKING:
    from ..workflow.repair_order import RepairOrder
    from .payment import Payment


class Invoice:
    """What the client owes for a finished repair."""

    def __init__(self, invoice_id: int, order: RepairOrder, issued_at: date, due_at: date) -> None:
        self.invoice_id = invoice_id
        self.order = order
        self.items: list[tuple[str, float]] = []
        self.issued_at = issued_at
        self.due_at = due_at
        self.status = "issued"
        self.payments: list[Payment] = []

    def add_item(self, name: str, amount: float) -> None:
        """Add a line item, refusing totals above the approved estimate."""
        if (self.order.estimate is not None
                and self.compute_total() + amount > self.order.estimate.compute_total()):
            raise EstimateExceededError("line item goes over the approved estimate")
        self.items.append((name, amount))

    def compute_total(self) -> float:
        """Sum of all line items."""
        return round(sum(amount for _, amount in self.items), 2)

    def mark_paid(self) -> None:
        """Close the invoice once fully paid."""
        if self.status == "paid":
            raise PaymentError("invoice is already paid")
        self.status = "paid"

    def is_overdue(self, today: date) -> bool:
        """True when unpaid past the due date."""
        return self.status != "paid" and today > self.due_at
