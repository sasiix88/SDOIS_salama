"""The result of a technician looking at a device."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from ..parts.spare_part import SparePart
    from ..staff.technician import Technician
    from .device import Device


class DiagnosticReport:
    """What the technician found and which parts it needs."""

    def __init__(self, report_id: int, device: Device, technician: Technician,
                 fault_code: str, severity: str, created_at: datetime) -> None:
        self.report_id = report_id
        self.device = device
        self.technician = technician
        self.fault_code = fault_code
        self.severity = severity
        self.created_at = created_at
        self.findings: list[str] = []
        self.recommended_parts: list[SparePart] = []

    def add_finding(self, text: str) -> None:
        """Append one finding line to the report."""
        self.findings.append(text)

    def needs_parts(self) -> bool:
        """True when at least one spare part is recommended."""
        return len(self.recommended_parts) > 0

    def parts_cost(self) -> float:
        """Total price of every recommended part."""
        return sum(part.unit_price for part in self.recommended_parts)
