"""A client rating of one repair."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..constants import MAX_RATING, MIN_RATING
from ..exceptions import RepairFirmError

if TYPE_CHECKING:
    from ..workflow.repair_order import RepairOrder


class Review:
    """A star rating with a comment for one order."""

    def __init__(self, review_id: int, order: RepairOrder, rating: int,
                 comment: str, created_at: date) -> None:
        if not MIN_RATING <= rating <= MAX_RATING:
            raise RepairFirmError(f"rating must be between {MIN_RATING} and {MAX_RATING}")
        self.review_id = review_id
        self.order = order
        self.rating = rating
        self.comment = comment
        self.created_at = created_at

    def is_positive(self) -> bool:
        """Ratings of four and up count as positive."""
        return self.rating >= 4

    def edit_comment(self, new_comment: str) -> None:
        """Replace the comment text."""
        self.comment = new_comment
