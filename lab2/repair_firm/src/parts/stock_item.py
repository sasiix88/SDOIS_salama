"""One part kind in the warehouse stock."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..exceptions import PartOutOfStockError

if TYPE_CHECKING:
    from .spare_part import SparePart


class StockItem:
    """How many units of one part the warehouse holds."""

    def __init__(self, part: SparePart, quantity: int, min_quantity: int, bin_location: str) -> None:
        self.part = part
        self.quantity = quantity
        self.reserved = 0
        self.min_quantity = min_quantity
        self.bin_location = bin_location

    def reserve(self, count: int) -> None:
        """Reserve units for an order, failing when stock is too low."""
        if count > self.available():
            raise PartOutOfStockError(f"only {self.available()} of {self.part.name} left")
        self.reserved += count

    def release(self, count: int) -> None:
        """Give back a reservation that is no longer needed."""
        self.reserved = max(0, self.reserved - count)

    def restock(self, count: int) -> None:
        """Add new units to the shelf."""
        self.quantity += count

    def below_minimum(self) -> bool:
        """True when free stock dropped under the reorder minimum."""
        return self.available() < self.min_quantity

    def available(self) -> int:
        """Units that are not reserved for other orders."""
        return self.quantity - self.reserved
