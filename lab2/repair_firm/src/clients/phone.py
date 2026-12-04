"""A phone device."""

from __future__ import annotations

from datetime import date

from .device import Device


class Phone(Device):
    """A mobile phone."""

    device_type = "phone"

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date, screen_size: float,
                 os_name: str, water_exposed: bool) -> None:
        super().__init__(device_id, brand, model, serial_number, purchase_date, warranty_until)
        self.screen_size = screen_size
        self.os_name = os_name
        self.water_exposed = water_exposed

    def is_portable(self) -> bool:
        """Phones travel with the client."""
        return True

    def backup_required(self) -> bool:
        """A water damaged phone must be backed up before repair."""
        return self.water_exposed
