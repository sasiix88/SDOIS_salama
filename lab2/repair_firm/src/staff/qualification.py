"""A skill certificate held by a technician."""

from __future__ import annotations

from datetime import date


class Qualification:
    """A certificate with skill tags and an expiry date."""

    def __init__(self, level: str, skill_tags: list[str], valid_until: date, issuer: str) -> None:
        self.level = level
        self.skill_tags = skill_tags
        self.valid_until = valid_until
        self.issuer = issuer

    def has_skill(self, skill: str) -> bool:
        """True when the skill tag is on this qualification."""
        return skill in self.skill_tags

    def is_expired(self, today: date) -> bool:
        """True when the qualification is past its validity date."""
        return today > self.valid_until

    def renew(self, new_date: date) -> None:
        """Extend the qualification to a new expiry date."""
        self.valid_until = new_date
