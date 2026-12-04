"""Shift plan for one employee."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import RepairFirmError
from .shift import Shift

if TYPE_CHECKING:
    from .employee import Employee


class WorkSchedule:
    """The shifts and vacation days of one employee."""

    def __init__(self, employee: Employee) -> None:
        self.employee = employee
        self.shifts: list[Shift] = []
        self.vacation_days: list[date] = []

    def is_available(self, day: date) -> bool:
        """True when the employee is not on vacation that day."""
        return day not in self.vacation_days

    def add_shift(self, shift: Shift) -> None:
        """Add a shift, refusing shifts that overlap an existing one."""
        for existing in self.shifts:
            if existing.conflicts_with(shift):
                raise RepairFirmError("shift conflicts with an existing one")
        self.shifts.append(shift)

    def request_vacation(self, day: date) -> None:
        """Take one vacation day."""
        self.vacation_days.append(day)

    def weekly_hours(self) -> int:
        """Total hours booked across all shifts."""
        return sum(shift.duration_hours() for shift in self.shifts)
