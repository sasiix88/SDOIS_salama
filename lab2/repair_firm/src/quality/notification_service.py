"""Sends templated messages to clients."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..exceptions import RepairFirmError
from .notification_template import NotificationTemplate

if TYPE_CHECKING:
    from ..clients.client import Client
    from ..workflow.repair_order import RepairOrder


class NotificationService:
    """Queues outgoing client notifications."""

    def __init__(self) -> None:
        self.templates: dict[str, NotificationTemplate] = {}
        self.outbox: list[str] = []

    def send(self, template_name: str, client: Client, values: dict[str, str]) -> str:
        """Render a template for a client and queue the message."""
        template = self.templates.get(template_name)
        if template is None:
            raise RepairFirmError(f"unknown template: {template_name}")
        message = template.render(values)
        self.outbox.append(f"to {client.full_name} via {template.channel}: {message}")
        return message

    def notify_ready_for_pickup(self, client: Client, order: RepairOrder) -> str:
        """Tell a client their device is ready."""
        return self.send("pickup", client,
                         {"name": client.full_name, "order": str(order.order_id)})

    def broadcast_promo(self, clients: list[Client], text: str) -> None:
        """Send one message to many clients."""
        for client in clients:
            self.outbox.append(f"to {client.full_name}: {text}")
