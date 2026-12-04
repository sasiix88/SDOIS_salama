"""A technician who repairs devices."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import InsufficientQualificationError
from .employee import Employee

if TYPE_CHECKING:
    from ..clients.device import Device
    from ..workflow.repair_order import RepairOrder
    from .qualification import Qualification


class Technician(Employee):
    """An employee who does the actual repairs."""

    def __init__(self, employee_id: int, full_name: str, hire_date: date,
                 base_salary: float, contact, qualification: Qualification,
                 specialization: str) -> None:
        super().__init__(employee_id, full_name, hire_date, base_salary, contact)
        self.qualification = qualification
        self.specialization = specialization
        self.active_orders: list[RepairOrder] = []

    def can_service(self, device: Device) -> bool:
        """True when specialization and qualification cover the device."""
        return (self.specialization == device.device_type
                and self.qualification.has_skill(device.device_type))

    def take_order(self, order: RepairOrder, device: Device, today: date) -> None:
        """Assign an order after checking skill and certificate expiry."""
        if not self.qualification.has_skill(device.device_type):
            raise InsufficientQualificationError(
                f"{self.full_name} cannot repair {device.device_type}")
        if self.qualification.is_expired(today):
            raise InsufficientQualificationError(
                f"{self.full_name}'s qualification expired")
        self.active_orders.append(order)
        order.set_technician(self)

    def complete_job(self, order: RepairOrder) -> None:
        """Drop a finished order from the active list."""
        if order in self.active_orders:
            self.active_orders.remove(order)

    def workload_count(self) -> int:
        """How many orders the technician is handling right now."""
        return len(self.active_orders)
