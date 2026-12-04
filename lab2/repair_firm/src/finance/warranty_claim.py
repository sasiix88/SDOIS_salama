"""A client asking for a free re-repair under warranty."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import WarrantyExpiredError

if TYPE_CHECKING:
    from ..clients.device import Device
    from .warranty_policy import WarrantyPolicy


class WarrantyClaim:
    """A claim that a repair failed and should be redone for free."""

    def __init__(self, claim_id: int, device: Device, policy: WarrantyPolicy,
                 repaired_at: date, filed_at: date, description: str) -> None:
        self.claim_id = claim_id
        self.device = device
        self.policy = policy
        self.repaired_at = repaired_at
        self.filed_at = filed_at
        self.description = description
        self.status = "draft"

    def file(self) -> None:
        """Register the claim if the warranty is still valid."""
        if not self.within_period():
            raise WarrantyExpiredError("warranty period is over")
        if self.policy.remaining_claims() <= 0:
            raise WarrantyExpiredError("no claims left on this policy")
        self.policy.claims_used += 1
        self.status = "open"

    def approve(self) -> None:
        """Accept the claim and schedule the re-repair."""
        self.status = "approved"

    def reject(self, reason: str) -> None:
        """Decline the claim with a reason."""
        self.status = "rejected"

    def within_period(self) -> bool:
        """True while the claim is inside the warranty window."""
        return self.filed_at <= self.policy.expires_on(self.repaired_at)
