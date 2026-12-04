"""The rules of the firm's own repair warranty."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..constants import MAX_WARRANTY_DEVICE_AGE

if TYPE_CHECKING:
    from ..clients.device import Device


class WarrantyPolicy:
    """The warranty the firm gives on its own repairs."""

    def __init__(self, policy_id: int, duration_months: int, covers_parts: bool,
                 covers_labor: bool, max_claims: int) -> None:
        self.policy_id = policy_id
        self.duration_months = duration_months
        self.covers_parts = covers_parts
        self.covers_labor = covers_labor
        self.max_claims = max_claims
        self.claims_used = 0

    def covers_device(self, device: Device, today: date) -> bool:
        """The firm warranty only covers reasonably young devices."""
        return device.age_years(today) <= MAX_WARRANTY_DEVICE_AGE

    def remaining_claims(self) -> int:
        """Claims still available under this policy."""
        return self.max_claims - self.claims_used

    def expires_on(self, repaired_at: date) -> date:
        """When the warranty for a repair done on that day ends."""
        month = repaired_at.month + self.duration_months
        year = repaired_at.year + (month - 1) // 12
        month = (month - 1) % 12 + 1
        return date(year, month, repaired_at.day)
