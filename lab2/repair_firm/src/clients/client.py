"""A client of the repair firm."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..exceptions import InvalidClientDataError

if TYPE_CHECKING:  # only for type hints, avoids circular imports
    from datetime import datetime

    from ..finance.loyalty_program import LoyaltyProgram
    from .address import Address
    from .contact_info import ContactInfo
    from .repair_request import RepairRequest


class Client:
    """A person whose devices the firm repairs."""

    def __init__(self, client_id: int, full_name: str, contact: ContactInfo,
                 address: Address, registered_at: datetime, loyalty: LoyaltyProgram) -> None:
        if not full_name or not full_name.strip():
            raise InvalidClientDataError("client name cannot be empty")
        self.client_id = client_id
        self.full_name = full_name
        self.contact = contact
        self.address = address
        self.registered_at = registered_at
        self.loyalty = loyalty
        self.requests: list[RepairRequest] = []

    def submit_request(self, request: RepairRequest) -> None:
        """Add a new repair request to this client's history."""
        self.requests.append(request)

    def update_contact(self, contact: ContactInfo) -> None:
        """Replace the stored contact information after checking it."""
        contact.validate_phone()
        contact.validate_email()
        self.contact = contact

    def order_history(self) -> list[RepairRequest]:
        """Return every request this client ever submitted."""
        return list(self.requests)

    def is_vip(self) -> bool:
        """A client is VIP when the loyalty tier is gold or platinum."""
        return self.loyalty.tier in ("gold", "platinum")
