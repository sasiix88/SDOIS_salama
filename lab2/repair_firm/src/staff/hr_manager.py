"""An HR manager who hires and plans trainings."""

from __future__ import annotations

from .employee import Employee


class HRManager(Employee):
    """An employee who hires people and plans trainings."""

    def __init__(self, employee_id: int, full_name: str, hire_date, base_salary: float,
                 contact, training_budget: float) -> None:
        super().__init__(employee_id, full_name, hire_date, base_salary, contact)
        self.vacancies: list[str] = []
        self.training_budget = training_budget
        self.trainings: list[tuple[str, float]] = []

    def open_vacancy(self, title: str) -> None:
        """Advertise a new open position."""
        self.vacancies.append(title)

    def schedule_training(self, topic: str, cost: float) -> None:
        """Book a training when the budget still allows it."""
        if self.training_cost_total() + cost > self.training_budget:
            raise ValueError("training budget is too small")
        self.trainings.append((topic, cost))

    def training_cost_total(self) -> float:
        """How much budget is already booked for trainings."""
        return sum(cost for _, cost in self.trainings)
