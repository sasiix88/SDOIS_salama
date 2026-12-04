"""One location of the firm."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from ..clients.address import Address
    from ..parts.warehouse import Warehouse
    from ..staff.employee import Employee
    from .fleet_vehicle import FleetVehicle


class BranchOffice:
    """A branch with its own staff, warehouse and vans."""

    def __init__(self, branch_id: int, address: Address, warehouse: Warehouse) -> None:
        self.branch_id = branch_id
        self.address = address
        self.staff: list[Employee] = []
        self.warehouse = warehouse
        self.vehicles: list[FleetVehicle] = []

    def add_employee(self, employee: Employee) -> None:
        """Hire someone into this branch."""
        self.staff.append(employee)

    def headcount(self) -> int:
        """How many people work here."""
        return len(self.staff)

    def available_vehicles(self) -> list[FleetVehicle]:
        """Vans that are not assigned to a technician right now."""
        return [vehicle for vehicle in self.vehicles if vehicle.assigned_to is None]
