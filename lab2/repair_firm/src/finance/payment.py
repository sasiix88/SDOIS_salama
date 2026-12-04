"""Money the client paid for an invoice."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import PaymentError

if TYPE_CHECKING:
    from .invoice import Invoice


class Payment:
    """One payment against one invoice."""

    def __init__(self, payment_id: int, invoice: Invoice, amount: float,
                 method: str, paid_at: date) -> None:
        self.payment_id = payment_id
        self.invoice = invoice
        self.amount = amount
        self.method = method
        self.paid_at = paid_at

    def process(self) -> None:
        """Validate the amount and mark the invoice paid."""
        self.verify_amount()
        self.invoice.mark_paid()
        self.invoice.payments.append(self)

    def verify_amount(self) -> bool:
        """The payment must match the invoice total exactly."""
        if self.amount != self.invoice.compute_total():
            raise PaymentError(
                f"paid {self.amount} but invoice is {self.invoice.compute_total()}")
        return True
