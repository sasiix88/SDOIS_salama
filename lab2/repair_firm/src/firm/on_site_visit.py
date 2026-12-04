"""A repair done at the client's home."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import InvalidOrderStateError

if TYPE_CHECKING:
    from ..clients.address import Address
    from ..workflow.repair_order import RepairOrder
    from .fleet_vehicle import FleetVehicle


class OnSiteVisit:
    """A technician visit outside the office."""

    def __init__(self, visit_id: int, order: RepairOrder, vehicle: FleetVehicle,
                 address: Address, scheduled_at: date) -> None:
        self.visit_id = visit_id
        self.order = order
        self.vehicle = vehicle
        self.address = address
        self.scheduled_at = scheduled_at
        self.status = "scheduled"

    def schedule(self) -> None:
        """Confirm the visit."""
        if self.status != "scheduled":
            raise InvalidOrderStateError("visit is already underway")
        self.status = "confirmed"

    def start(self) -> None:
        """The technician is on the way."""
        if self.status != "confirmed":
            raise InvalidOrderStateError("visit was not confirmed")
        self.status = "in_progress"

    def complete(self) -> None:
        """Finish the visit."""
        if self.status != "in_progress":
            raise InvalidOrderStateError("visit is not in progress")
        self.status = "done"

    def is_emergency(self) -> bool:
        """True when the request behind the visit is urgent."""
        return self.order.request.urgency == "urgent"
