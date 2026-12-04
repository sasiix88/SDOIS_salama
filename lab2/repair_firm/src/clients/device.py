"""Base class for every device the firm can repair."""

from __future__ import annotations

from datetime import date


class Device:
    """A device a client brings in for repair."""

    device_type = "device"  # subclasses override this label

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date) -> None:
        self.device_id = device_id
        self.brand = brand
        self.model = model
        self.serial_number = serial_number
        self.purchase_date = purchase_date
        self.warranty_until = warranty_until

    def age_years(self, today: date) -> int:
        """Whole years since the device was bought."""
        years = today.year - self.purchase_date.year
        if (today.month, today.day) < (self.purchase_date.month, self.purchase_date.day):
            years -= 1
        return years

    def under_warranty(self, today: date) -> bool:
        """True when the factory warranty still covers the device."""
        return today <= self.warranty_until

    def describe(self) -> str:
        """Human readable one liner for receipts and menus."""
        return f"{self.brand} {self.model} (s/n {self.serial_number})"
