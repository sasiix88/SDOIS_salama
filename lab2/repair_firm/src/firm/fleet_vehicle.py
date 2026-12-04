"""A van used for on-site repairs."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..constants import SERVICE_INTERVAL_DAYS

if TYPE_CHECKING:
    from ..clients.address import Address
    from ..staff.technician import Technician


class FleetVehicle:
    """A company van for house calls."""

    def __init__(self, plate: str, model: str) -> None:
        self.plate = plate
        self.model = model
        self.mileage = 0
        self.last_service_at: date | None = None
        self.assigned_to: Technician | None = None

    def assign(self, technician: Technician) -> None:
        """Give the van to a technician."""
        self.assigned_to = technician

    def needs_service(self, today: date) -> bool:
        """True when the van drove past the service interval."""
        if self.last_service_at is None:
            return True
        return (today - self.last_service_at).days >= SERVICE_INTERVAL_DAYS

    def log_trip(self, kilometers: int, destination: Address) -> str:
        """Record a trip to a client address."""
        self.mileage += kilometers
        return f"trip to {destination.city}: {kilometers} km"
