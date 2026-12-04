"""The repair firm that ties every subsystem together."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ..exceptions import (DeviceNotSupportedError, InvalidOrderStateError,
                          OrderNotFoundError, TechnicianNotAvailableError)
from ..workflow.repair_order import RepairOrder
from .branch_office import BranchOffice
from .repair_catalog import RepairCatalog

if TYPE_CHECKING:
    from ..clients.client import Client
    from ..clients.repair_request import RepairRequest
    from ..staff.technician import Technician
    from ..staff.work_schedule import WorkSchedule


class RepairFirm:
    """The whole company: branches, clients and orders."""

    def __init__(self, name: str, catalog: RepairCatalog) -> None:
        self.name = name
        self.branches: list[BranchOffice] = []
        self.clients: list[Client] = []
        self.orders: list[RepairOrder] = []
        self.catalog = catalog

    def register_client(self, client: Client) -> None:
        """Add a client to the firm."""
        self.clients.append(client)

    def open_order(self, order_id: int, request: RepairRequest, opened_at: date) -> RepairOrder:
        """Create a repair order from an approved request."""
        if not self.catalog.supports_device(request.device):
            raise DeviceNotSupportedError(f"we do not repair {request.device.device_type}")
        order = RepairOrder(order_id, request, opened_at)
        self.orders.append(order)
        return order

    def assign_best_technician(self, order: RepairOrder, technicians: list[Technician],
                               schedules: dict[Technician, WorkSchedule], day: date) -> Technician:
        """Give the order to a free qualified technician."""
        for technician in technicians:
            if technician.can_service(order.request.device) and schedules[technician].is_available(day):
                technician.take_order(order, order.request.device, day)
                return technician
        raise TechnicianNotAvailableError("no qualified technician is free")

    def close_order(self, order_id: int, day: date) -> RepairOrder:
        """Archive a finished order and free its technician."""
        for order in self.orders:
            if order.order_id == order_id:
                if order.status != "done":
                    raise InvalidOrderStateError(f"order {order_id} is still {order.status}")
                if order.technician is not None:
                    order.technician.complete_job(order)
                order.closed_at = day
                return order
        raise OrderNotFoundError(f"no order with id {order_id}")

    def monthly_summary(self) -> str:
        """Short text report about the firm state."""
        finished = sum(1 for order in self.orders if order.is_finished())
        return (f"{self.name}: {len(self.clients)} clients, "
                f"{len(self.orders)} orders, {finished} finished")
