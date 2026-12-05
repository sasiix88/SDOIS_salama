"""A client's request to have a device repaired."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..constants import URGENT_FEE_PERCENT

if TYPE_CHECKING:
    from datetime import datetime

    from .client import Client
    from .device import Device


class RepairRequest:
    """One device brought in by one client."""

    def __init__(self, request_id: int, client: Client, device: Device,
                 description: str, urgency: str, created_at: datetime) -> None:
        self.request_id = request_id
        self.client = client
        self.device = device
        self.description = description
        self.urgency = urgency
        self.created_at = created_at
        self.status = "new"

    def approve(self) -> None:
        """Mark the request as accepted by the firm."""
        self.status = "approved"

    def reject(self) -> None:
        """Mark the request as declined by the firm."""
        self.status = "rejected"

    def urgency_fee(self, base_price: float) -> float:
        """Price after the urgent surcharge, when the request is urgent."""
        if self.urgency == "urgent":
            return round(base_price * (1 + URGENT_FEE_PERCENT / 100), 2)
        return base_price
