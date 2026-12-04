"""A delivery carrying one purchase order."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .purchase_order import PurchaseOrder


class Shipment:
    """The parcel that brings a purchase order to the firm."""

    def __init__(self, shipment_id: int, purchase_order: PurchaseOrder,
                 carrier: str, tracking_number: str) -> None:
        self.shipment_id = shipment_id
        self.purchase_order = purchase_order
        self.carrier = carrier
        self.tracking_number = tracking_number
        self.delivered_at: date | None = None

    def mark_delivered(self, day: date) -> None:
        """Record the delivery day and close the purchase order."""
        self.delivered_at = day
        self.purchase_order.mark_received()

    def is_late(self, today: date) -> bool:
        """True when the delivery is past the expected date."""
        if self.purchase_order.expected_at is None or self.delivered_at is not None:
            return False
        return today > self.purchase_order.expected_at
