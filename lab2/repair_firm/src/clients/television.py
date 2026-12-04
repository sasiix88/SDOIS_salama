"""A television device."""

from __future__ import annotations

from datetime import date

from ..constants import WALL_MOUNT_DIAGONAL
from .device import Device


class Television(Device):
    """A tv set."""

    device_type = "television"

    def __init__(self, device_id: int, brand: str, model: str, serial_number: str,
                 purchase_date: date, warranty_until: date, diagonal: float,
                 panel_type: str, smart_features: bool) -> None:
        super().__init__(device_id, brand, model, serial_number, purchase_date, warranty_until)
        self.diagonal = diagonal
        self.panel_type = panel_type
        self.smart_features = smart_features

    def needs_wall_mount(self) -> bool:
        """Big tvs are mounted on the wall, small ones stand on feet."""
        return self.diagonal >= WALL_MOUNT_DIAGONAL

    def panel_repairable(self) -> bool:
        """LCD panels are repaired in house, other panels are replaced."""
        return self.panel_type == "LCD"
