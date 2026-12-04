"""A receptionist at the front desk."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from .employee import Employee

if TYPE_CHECKING:
    from ..clients.device import Device


class Receptionist(Employee):
    """An employee who receives clients and devices."""

    def __init__(self, employee_id: int, full_name: str, hire_date, base_salary: float,
                 contact, languages: list[str], counter_id: int) -> None:
        super().__init__(employee_id, full_name, hire_date, base_salary, contact)
        self.languages = languages
        self.counter_id = counter_id

    def check_in_device(self, device: Device) -> str:
        """Register a device as received and print a claim stub."""
        return f"checked in: {device.describe()}"

    def schedule_pickup(self, day: date) -> str:
        """Agree a pickup day with the client."""
        return f"pickup scheduled for {day}"
