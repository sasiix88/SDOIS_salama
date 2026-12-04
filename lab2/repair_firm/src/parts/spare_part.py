"""A spare part the firm can install."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..constants import PART_MARKUP_PERCENT

if TYPE_CHECKING:
    from .part_category import PartCategory
    from ..clients.device import Device


class SparePart:
    """One sellable spare part."""

    def __init__(self, part_id: int, name: str, category: PartCategory,
                 unit_price: float, compatible_models: list[str]) -> None:
        self.part_id = part_id
        self.name = name
        self.category = category
        self.unit_price = unit_price
        self.compatible_models = compatible_models

    def is_compatible(self, device: Device) -> bool:
        """True when the device model is in the compatibility list."""
        return device.model in self.compatible_models

    def price_with_markup(self) -> float:
        """Client price with the firm markup added."""
        return round(self.unit_price * (1 + PART_MARKUP_PERCENT / 100), 2)
