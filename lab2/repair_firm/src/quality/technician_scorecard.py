"""Monthly numbers for one technician."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..staff.technician import Technician
    from .review import Review


class TechnicianScorecard:
    """Jobs and rework counted for one technician."""

    def __init__(self, technician: Technician, period: str) -> None:
        self.technician = technician
        self.period = period
        self.jobs_done = 0
        self.rework_count = 0

    def efficiency(self) -> float:
        """Finished jobs minus rework, never below zero."""
        return max(0.0, float(self.jobs_done - self.rework_count))

    def rework_rate(self) -> float:
        """Share of jobs that came back."""
        if self.jobs_done == 0:
            return 0.0
        return round(self.rework_count / self.jobs_done, 2)

    def rating(self, reviews: list[Review]) -> float:
        """Mean rating of this technician's reviews."""
        if not reviews:
            return 0.0
        return round(sum(review.rating for review in reviews) / len(reviews), 2)
