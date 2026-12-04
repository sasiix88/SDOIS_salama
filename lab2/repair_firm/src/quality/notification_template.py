"""Reusable message text with named placeholders."""


class NotificationTemplate:
    """A message body with {placeholder} holes in it."""

    def __init__(self, name: str, channel: str, body: str) -> None:
        self.name = name
        self.channel = channel
        self.body = body
        self.placeholders: list[str] = []

    def render(self, values: dict[str, str]) -> str:
        """Fill the placeholders with real values."""
        text = self.body
        for key, value in values.items():
            text = text.replace("{" + key + "}", value)
        return text

    def add_placeholder(self, name: str) -> None:
        """Declare a placeholder used by this template."""
        self.placeholders.append(name)
