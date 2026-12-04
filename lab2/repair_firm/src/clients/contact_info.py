"""Ways to reach a client."""


class ContactInfo:
    """Phone and email details of one client."""

    def __init__(self, phone: str, email: str, preferred_channel: str, notes: str = "") -> None:
        self.phone = phone
        self.email = email
        self.preferred_channel = preferred_channel
        self.notes = notes

    def validate_phone(self) -> bool:
        """Check the phone number has enough digits."""
        digits = "".join(char for char in self.phone if char.isdigit())
        if len(digits) < 7:
            raise ValueError("phone number must have at least 7 digits")
        return True

    def validate_email(self) -> bool:
        """Check the email has one @ and a dot after it."""
        if "@" not in self.email or "." not in self.email.split("@")[-1]:
            raise ValueError("email must look like name@example.com")
        return True

    def can_notify(self) -> bool:
        """True when the preferred channel holds valid data."""
        if self.preferred_channel == "phone":
            return self.validate_phone()
        if self.preferred_channel == "email":
            return self.validate_email()
        return False
