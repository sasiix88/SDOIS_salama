"""A group of similar spare parts."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .spare_part import SparePart


class PartCategory:
    """A category like screens, drums or coolants."""

    def __init__(self, name: str, description: str, certified_only: bool) -> None:
        self.name = name
        self.description = description
        self.certified_only = certified_only
        self.parts: list[SparePart] = []

    def register_part(self, part: SparePart) -> None:
        """Add a part to this category."""
        self.parts.append(part)

    def is_restricted(self) -> bool:
        """True when only certified staff may install these parts."""
        return self.certified_only
