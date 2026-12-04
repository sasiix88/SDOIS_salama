"""An engineer for complex repairs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .employee import Employee

if TYPE_CHECKING:
    from ..clients.diagnostic_report import DiagnosticReport


class Engineer(Employee):
    """An employee who handles complex repairs and signs off reports."""

    def __init__(self, employee_id: int, full_name: str, hire_date, base_salary: float,
                 contact, degree: str) -> None:
        super().__init__(employee_id, full_name, hire_date, base_salary, contact)
        self.degree = degree
        self.certifications: list[str] = []
        self.current_project: str | None = None

    def design_repair_plan(self, description: str) -> str:
        """Turn a fault description into a short repair plan."""
        self.current_project = description
        return f"plan: inspect, test, repair - {description}"

    def sign_off_report(self, report: DiagnosticReport) -> None:
        """Approve a diagnostic report as complete."""
        report.add_finding(f"signed off by engineer ({self.full_name})")
