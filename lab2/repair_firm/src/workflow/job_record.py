"""Hours one technician spent on one order."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .price_list import PriceList
    from .repair_order import RepairOrder
    from ..staff.technician import Technician


class JobRecord:
    """A log entry of actual repair work."""

    def __init__(self, record_id: int, order: RepairOrder, technician: Technician,
                 description: str, hours: float, day: date, billable: bool = True) -> None:
        self.record_id = record_id
        self.order = order
        self.technician = technician
        self.description = description
        self.hours = hours
        self.day = day
        self.billable = billable

    def billable_amount(self, price_list: PriceList) -> float:
        """What this record adds to the bill."""
        if not self.is_billable():
            return 0.0
        return price_list.labor_cost(self.technician.specialization, self.hours)

    def is_billable(self) -> bool:
        """True when the client pays for these hours."""
        return self.billable
