"""Base class for every person the firm employs."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..clients.contact_info import ContactInfo


class Employee:
    """A person working for the repair firm."""

    def __init__(self, employee_id: int, full_name: str, hire_date: date,
                 base_salary: float, contact: ContactInfo) -> None:
        self.employee_id = employee_id
        self.full_name = full_name
        self.hire_date = hire_date
        self.base_salary = base_salary
        self.contact = contact

    def years_worked(self, today: date) -> int:
        """Whole years since the employee was hired."""
        years = today.year - self.hire_date.year
        if (today.month, today.day) < (self.hire_date.month, self.hire_date.day):
            years -= 1
        return years

    def compute_monthly_pay(self) -> float:
        """Monthly pay is just the base salary for plain employees."""
        return self.base_salary

    def is_anniversary_month(self, today: date) -> bool:
        """True when the hire anniversary falls in the given month."""
        return today.month == self.hire_date.month
