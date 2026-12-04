"""An external shop the firm orders spare parts from."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import InvalidPartError
from .purchase_order import PurchaseOrder

if TYPE_CHECKING:
    from .spare_part import SparePart


class Supplier:
    """A shop selling spare parts to the firm."""

    def __init__(self, supplier_id: int, name: str, rating: float, lead_time_days: int) -> None:
        self.supplier_id = supplier_id
        self.name = name
        self.rating = rating
        self.lead_time_days = lead_time_days
        self.catalog: list[SparePart] = []
        self.orders: list[PurchaseOrder] = []

    def order_part(self, part: SparePart, quantity: int, created_at: date) -> PurchaseOrder:
        """Create a purchase order for a part from the catalog."""
        if part not in self.catalog:
            raise InvalidPartError(f"{part.name} is not in the {self.name} catalog")
        order = PurchaseOrder(len(self.orders) + 1, self, created_at)
        order.add_item(part, quantity)
        self.orders.append(order)
        return order

    def reliability_score(self) -> float:
        """Rating adjusted by delivery speed, faster is better."""
        return round(self.rating - self.lead_time_days / 10, 2)

    def adjust_rating(self, delta: float) -> None:
        """Nudge the rating after good or bad experience."""
        self.rating = max(0.0, min(5.0, self.rating + delta))
