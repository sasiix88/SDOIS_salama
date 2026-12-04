"""What the firm can repair and what it charges."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..clients.device import Device
    from ..workflow.price_list import PriceList


class RepairCatalog:
    """The list of supported devices and services."""

    def __init__(self, price_list: PriceList) -> None:
        self.supported_types: list[str] = []
        self.service_names: list[str] = []
        self.price_list = price_list

    def supports_device(self, device: Device) -> bool:
        """True when the device type is supported."""
        return device.device_type in self.supported_types

    def add_service(self, name: str) -> None:
        """Offer a new named service."""
        self.service_names.append(name)

    def service_price(self, name: str) -> float:
        """Fee for a named service from the price list."""
        return self.price_list.service_fee(name)
