"""An employee who checks the warehouse records."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..staff.employee import Employee
    from .spare_part import SparePart
    from .warehouse import Warehouse


class InventoryAuditor:
    """Counts parts and compares them with the book stock."""

    def __init__(self, auditor: Employee, warehouse: Warehouse, audit_date: date) -> None:
        self.auditor = auditor
        self.warehouse = warehouse
        self.audit_date = audit_date
        self.notes: list[str] = []

    def count_discrepancies(self, counted: dict[SparePart, int]) -> int:
        """Compare counted units with the book stock."""
        discrepancies = 0
        for part, quantity in counted.items():
            item = self.warehouse.find_stock_item(part)
            book = item.quantity if item is not None else 0
            if book != quantity:
                discrepancies += 1
        return discrepancies

    def valuation(self) -> float:
        """Book value of the warehouse stock."""
        return self.warehouse.total_value()

    def log_finding(self, text: str) -> None:
        """Write one audit note."""
        self.notes.append(text)
