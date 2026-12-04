"""Money returned to a client."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..exceptions import PaymentError

if TYPE_CHECKING:
    from datetime import date
    from ..staff.employee import Employee
    from .payment import Payment


class Refund:
    """A refund of a previous payment."""

    def __init__(self, refund_id: int, payment: Payment, reason: str, amount: float) -> None:
        self.refund_id = refund_id
        self.payment = payment
        self.reason = reason
        self.amount = amount
        self.approved_by: Employee | None = None

    def approve(self, manager: Employee) -> None:
        """A manager signs off the refund."""
        self.approved_by = manager

    def execute(self) -> bool:
        """Pay the refund out; only approved refunds go through."""
        if self.approved_by is None:
            raise PaymentError("refund was not approved")
        if self.amount > self.payment.amount:
            raise PaymentError("refund is larger than the payment")
        return True
