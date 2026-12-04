"""One step of a repair, like diagnosis or testing."""

from __future__ import annotations

from datetime import date

from ..exceptions import InvalidOrderStateError


class RepairStage:
    """A single stage inside a repair order."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.status = "pending"
        self.started_at: date | None = None
        self.completed_at: date | None = None
        self.notes: list[str] = []

    def start(self, day: date) -> None:
        """Begin the stage."""
        if self.status != "pending":
            raise InvalidOrderStateError(f"stage {self.name} cannot start from {self.status}")
        self.status = "in_progress"
        self.started_at = day

    def complete(self, day: date) -> None:
        """Finish the stage."""
        if self.status != "in_progress":
            raise InvalidOrderStateError(f"stage {self.name} is not in progress")
        self.status = "done"
        self.completed_at = day

    def add_note(self, text: str) -> None:
        """Attach a note to the stage."""
        self.notes.append(text)
