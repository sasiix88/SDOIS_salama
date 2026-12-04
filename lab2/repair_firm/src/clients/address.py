"""A postal address of a client or a branch office."""


class Address:
    """Where somebody or something is located."""

    def __init__(self, city: str, street: str, building: str, apartment: str, postal_code: str) -> None:
        self.city = city
        self.street = street
        self.building = building
        self.apartment = apartment
        self.postal_code = postal_code

    def format_full(self) -> str:
        """One line with every address part."""
        parts = [self.city, self.street, self.building]
        if self.apartment:
            parts.append("apt " + self.apartment)
        parts.append(self.postal_code)
        return ", ".join(parts)

    def in_service_zone(self, zones: list[str]) -> bool:
        """True when the city is inside the given service zones."""
        return self.city in zones

    def distance_to(self, other: "Address") -> int:
        """Naive distance score: same city is close, other cities are far."""
        if self.city == other.city:
            return 1
        return 10
