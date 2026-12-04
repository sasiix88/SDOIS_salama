"""The stock room of one branch."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..exceptions import RepairFirmError

if TYPE_CHECKING:
    from datetime import date
    from ..clients.address import Address
    from .spare_part import SparePart
    from .stock_item import StockItem


class Warehouse:
    """The parts storage of one branch office."""

    def __init__(self, warehouse_id: int, address: Address, capacity: int) -> None:
        self.warehouse_id = warehouse_id
        self.address = address
        self.capacity = capacity
        self.stock: list[StockItem] = []

    def add_stock(self, item: StockItem) -> None:
        """Put a stock item on the shelf, refusing to exceed capacity."""
        if len(self.stock) >= self.capacity:
            raise RepairFirmError("warehouse is full")
        self.stock.append(item)

    def find_stock_item(self, part: SparePart) -> StockItem | None:
        """Return the stock item for a part, or None."""
        for item in self.stock:
            if item.part is part:
                return item
        return None

    def total_value(self) -> float:
        """Money value of everything on the shelves."""
        return sum(item.part.unit_price * item.quantity for item in self.stock)

    def total_parts(self) -> int:
        """How many physical units are stored."""
        return sum(item.quantity for item in self.stock)
