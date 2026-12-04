"""Points a client collects with every repair."""

from __future__ import annotations


class LoyaltyProgram:
    """The loyalty points of one client."""

    def __init__(self, tier: str, points: int, redeem_rate: float) -> None:
        self.tier = tier
        self.points = points
        self.redeem_rate = redeem_rate

    def earn(self, amount_spent: float) -> None:
        """One point per whole unit of currency spent."""
        self.points += int(amount_spent)

    def redeem(self, count: int) -> float:
        """Turn points back into money."""
        count = min(count, self.points)
        self.points -= count
        return round(count * self.redeem_rate, 2)

    def points_value(self) -> float:
        """Money value of all stored points."""
        return round(self.points * self.redeem_rate, 2)
