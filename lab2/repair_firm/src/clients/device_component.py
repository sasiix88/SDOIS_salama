"""A named part inside a device, tracked during diagnostics."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .device import Device
    from ..parts.spare_part import SparePart


class DeviceComponent:
    """One component of a device (screen, drum, compressor...)."""

    def __init__(self, component_id: int, device: Device, name: str,
                 replacement_part: SparePart | None = None) -> None:
        self.component_id = component_id
        self.device = device
        self.name = name
        self.is_faulty = False
        self.replacement_part = replacement_part

    def mark_faulty(self) -> None:
        """Flag this component as broken after diagnostics."""
        self.is_faulty = True

    def needs_replacement(self) -> bool:
        """True when the component is faulty and a spare part is linked."""
        return self.is_faulty and self.replacement_part is not None
