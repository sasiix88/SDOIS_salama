"""The priced plan for one repair."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import InvalidPartError

if TYPE_CHECKING:
    from ..finance.discount import Discount
    from ..parts.stock_item import StockItem
    from .repair_order import RepairOrder


class Estimate:
    """Labor plus parts priced for the client."""

    def __init__(self, estimate_id: int, order: RepairOrder, labor_hours: float,
                 labor_rate: float, client_budget: float, created_at: date) -> None:
        self.estimate_id = estimate_id
        self.order = order
        self.labor_hours = labor_hours
        self.labor_rate = labor_rate
        self.parts: list[StockItem] = []
        self.discount: Discount | None = None
        self.client_budget = client_budget
        self.created_at = created_at

    def add_part(self, item: StockItem, count: int = 1) -> None:
        """Add a part after checking it fits the device."""
        device = self.order.request.device
        if not item.part.is_compatible(device):
            raise InvalidPartError(f"{item.part.name} does not fit {device.model}")
        item.reserve(count)
        self.parts.append(item)

    def compute_total(self) -> float:
        """Labor cost plus every part price, minus the discount."""
        total = self.labor_hours * self.labor_rate
        total += sum(item.part.price_with_markup() for item in self.parts)
        if self.discount is not None and self.discount.applies_to(total, self.created_at):
            total -= total * self.discount.effective_percent() / 100
        return round(total, 2)

    def apply_discount(self, discount: Discount) -> None:
        """Attach a discount to this estimate."""
        self.discount = discount

    def exceeds_budget(self) -> bool:
        """True when the total is over the client budget."""
        return self.compute_total() > self.client_budget
