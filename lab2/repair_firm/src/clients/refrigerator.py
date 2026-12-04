"""A refrigerator device."""

from __future__ import annotations

from datetime import date

from .device import Device


class Refrigerator(Device):
    """A fridge."""

    device_type = "refrigerator"

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date, freezer_count: int,
                 ice_maker: bool, coolant_type: str) -> None:
        super().__init__(device_id, brand, model, serial_number, purchase_date, warranty_until)
        self.freezer_count = freezer_count
        self.ice_maker = ice_maker
        self.coolant_type = coolant_type

    def requires_on_site(self) -> bool:
        """Fridges are repaired where they stand."""
        return True

    def coolant_refill_supported(self) -> bool:
        """Only common coolants can be refilled by the firm."""
        return self.coolant_type in ("R600a", "R134a")
