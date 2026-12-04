"""A laptop device."""

from __future__ import annotations

from datetime import date

from .device import Device


class Laptop(Device):
    """A portable computer."""

    device_type = "laptop"

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date, cpu_model: str,
                 ram_gb: int, storage_type: str) -> None:
        super().__init__(device_id, brand, model, serial_number, purchase_date, warranty_until)
        self.cpu_model = cpu_model
        self.ram_gb = ram_gb
        self.storage_type = storage_type

    def is_portable(self) -> bool:
        """Laptops travel with the client."""
        return True

    def supports_ram_upgrade(self) -> bool:
        """Laptops under 32 GB can still take more RAM."""
        return self.ram_gb < 32
