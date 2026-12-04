"""An order the firm places at a supplier."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from ..exceptions import RepairFirmError

if TYPE_CHECKING:
    from .spare_part import SparePart
    from .supplier import Supplier


class PurchaseOrder:
    """A parts order sent to one supplier."""

    def __init__(self, order_id: int, supplier: Supplier, created_at: date) -> None:
        self.order_id = order_id
        self.supplier = supplier
        self.items: dict[SparePart, int] = {}
        self.status = "draft"
        self.created_at = created_at
        self.expected_at: date | None = None

    def add_item(self, part: SparePart, quantity: int) -> None:
        """Add a part quantity to the order."""
        self.items[part] = self.items.get(part, 0) + quantity

    def confirm(self) -> None:
        """Lock the order and compute the expected delivery date."""
        if self.status != "draft":
            raise RepairFirmError("only draft orders can be confirmed")
        self.status = "confirmed"
        self.expected_at = self.created_at + timedelta(days=self.supplier.lead_time_days)

    def total_cost(self) -> float:
        """Sum of part prices times quantities."""
        return sum(part.unit_price * qty for part, qty in self.items.items())

    def mark_received(self) -> None:
        """Flag the order as delivered to the warehouse."""
        if self.status != "confirmed":
            raise RepairFirmError("order was not confirmed yet")
        self.status = "received"
