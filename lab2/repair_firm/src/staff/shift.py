"""One work shift."""

from __future__ import annotations

from datetime import date


class Shift:
    """A block of working time on one day."""

    def __init__(self, day: date, start_hour: int, end_hour: int, location: str) -> None:
        self.day = day
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.location = location

    def duration_hours(self) -> int:
        """Length of the shift in hours."""
        return self.end_hour - self.start_hour

    def conflicts_with(self, other: "Shift") -> bool:
        """True when two shifts overlap on the same day."""
        return (self.day == other.day
                and self.start_hour < other.end_hour
                and other.start_hour < self.end_hour)
