"""A manager who leads a team."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .employee import Employee

if TYPE_CHECKING:
    from ..workflow.estimate import Estimate


class Manager(Employee):
    """An employee who leads a team and approves big estimates."""

    def __init__(self, employee_id: int, full_name: str, hire_date, base_salary: float,
                 contact, department: str, approval_limit: float) -> None:
        super().__init__(employee_id, full_name, hire_date, base_salary, contact)
        self.department = department
        self.team: list[Employee] = []
        self.approval_limit = approval_limit

    def add_to_team(self, employee: Employee) -> None:
        """Put an employee under this manager."""
        self.team.append(employee)

    def approve_estimate(self, estimate: Estimate) -> bool:
        """Approve an estimate only when it fits the approval limit."""
        return estimate.compute_total() <= self.approval_limit

    def team_payroll(self) -> float:
        """Sum of monthly pay for the whole team."""
        return sum(member.compute_monthly_pay() for member in self.team)
