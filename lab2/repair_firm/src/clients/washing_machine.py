"""A washing machine device."""

from __future__ import annotations

from datetime import date

from ..constants import MAX_PORTABLE_DRUM_KG
from .device import Device


class WashingMachine(Device):
    """A washing machine."""

    device_type = "washing_machine"

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date, capacity_kg: float,
                 front_load: bool, has_dryer: bool) -> None:
        super().__init__(device_id, brand, model, serial_number, purchase_date, warranty_until)
        self.capacity_kg = capacity_kg
        self.front_load = front_load
        self.has_dryer = has_dryer

    def requires_on_site(self) -> bool:
        """Washing machines are too heavy to carry into the shop."""
        return True

    def drum_replaceable(self) -> bool:
        """Small drums can be swapped in the workshop."""
        return self.capacity_kg <= MAX_PORTABLE_DRUM_KG
