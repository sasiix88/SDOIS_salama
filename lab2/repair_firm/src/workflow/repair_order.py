"""The repair of one device, tracked through stages."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import InvalidOrderStateError
from .repair_stage import RepairStage

if TYPE_CHECKING:
    from ..clients.repair_request import RepairRequest
    from ..staff.technician import Technician
    from .estimate import Estimate


class RepairOrder:
    """The full repair job for one request."""

    def __init__(self, order_id: int, request: RepairRequest, opened_at: date) -> None:
        self.order_id = order_id
        self.request = request
        self.technician: Technician | None = None
        self.stages: list[RepairStage] = []
        self.estimate: Estimate | None = None
        self.status = "open"
        self.opened_at = opened_at
        self.closed_at: date | None = None

    def advance_stage(self, day: date) -> None:
        """Move the order one step forward through its stages."""
        if self.status != "open":
            raise InvalidOrderStateError(f"order {self.order_id} is {self.status}")
        for stage in self.stages:
            if stage.status == "in_progress":
                stage.complete(day)
                next_index = self.stages.index(stage) + 1
                if next_index < len(self.stages):
                    self.stages[next_index].start(day)
                else:
                    self.status = "done"
                    self.closed_at = day
                return
        for stage in self.stages:
            if stage.status == "pending":
                stage.start(day)
                return
        raise InvalidOrderStateError("no stage left to advance")

    def current_stage(self) -> RepairStage | None:
        """The stage that is running right now, if any."""
        for stage in self.stages:
            if stage.status == "in_progress":
                return stage
        return None

    def set_technician(self, technician: Technician) -> None:
        """Attach the technician who will do the repair."""
        self.technician = technician

    def is_finished(self) -> bool:
        """True when every stage is done."""
        return self.status == "done"

    def days_open(self, today: date) -> int:
        """How many days the order has been open."""
        end = self.closed_at if self.closed_at is not None else today
        return (end - self.opened_at).days
