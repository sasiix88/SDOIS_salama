"""Monthly quality overview built from reviews and complaints."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..staff.technician import Technician
    from .complaint import Complaint
    from .review import Review
    from .technician_scorecard import TechnicianScorecard


class ServiceQualityMonitor:
    """Tracks how happy the clients were this period."""

    def __init__(self, period: str) -> None:
        self.period = period
        self.reviews: list[Review] = []
        self.complaints: list[Complaint] = []

    def average_rating(self) -> float:
        """Mean review rating, 0.0 when there are no reviews."""
        if not self.reviews:
            return 0.0
        return round(sum(review.rating for review in self.reviews) / len(self.reviews), 2)

    def complaints_ratio(self, orders_count: int) -> float:
        """Complaints per order."""
        if orders_count == 0:
            return 0.0
        return round(len(self.complaints) / orders_count, 2)

    def top_technician(self, scorecards: list[TechnicianScorecard]) -> Technician | None:
        """Technician with the best scorecard efficiency."""
        best = None
        best_score = -1.0
        for card in scorecards:
            if card.efficiency() > best_score:
                best_score = card.efficiency()
                best = card.technician
        return best

    def worst_rating(self) -> Review | None:
        """The lowest rated review."""
        if not self.reviews:
            return None
        worst = self.reviews[0]
        for review in self.reviews:
            if review.rating < worst.rating:
                worst = review
        return worst
