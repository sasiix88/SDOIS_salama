"""A client complaint about a repair."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import RepairFirmError

if TYPE_CHECKING:
    from ..clients.client import Client
    from ..staff.employee import Employee
    from ..workflow.repair_order import RepairOrder


class Complaint:
    """A complaint tied to one order."""

    def __init__(self, complaint_id: int, client: Client, order: RepairOrder, text: str) -> None:
        self.complaint_id = complaint_id
        self.client = client
        self.order = order
        self.text = text
        self.status = "new"
        self.assigned_to: Employee | None = None
        self.opened_at: date | None = None

    def open(self, day: date) -> None:
        """Register the complaint on a given day."""
        self.opened_at = day
        self.status = "open"

    def resolve(self) -> None:
        """Close the complaint as solved."""
        if self.status != "open":
            raise RepairFirmError("complaint is not open")
        self.status = "resolved"

    def escalate(self, employee: Employee) -> None:
        """Hand the complaint to a manager."""
        self.assigned_to = employee

    def days_open(self, today: date) -> int:
        """How long the complaint has been unresolved."""
        if self.opened_at is None:
            return 0
        return (today - self.opened_at).days
