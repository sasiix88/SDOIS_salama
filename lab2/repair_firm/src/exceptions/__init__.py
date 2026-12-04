"""Custom exceptions for the repair firm domain.

Every error the domain can raise derives from RepairFirmError, so callers
can catch the whole family with one except clause.
"""


class RepairFirmError(Exception):
    """Base class for every repair firm error."""


class InvalidClientDataError(RepairFirmError):
    """Raised when a client name, phone or email is not valid."""


class DeviceNotSupportedError(RepairFirmError):
    """Raised when the firm does not repair this kind of device."""


class TechnicianNotAvailableError(RepairFirmError):
    """Raised when no free technician can take the order."""


class InsufficientQualificationError(RepairFirmError):
    """Raised when a technician is not qualified for the device."""


class PartOutOfStockError(RepairFirmError):
    """Raised when the warehouse cannot cover a reservation."""


class InvalidPartError(RepairFirmError):
    """Raised when a part does not fit the device or is not sold."""


class OrderNotFoundError(RepairFirmError):
    """Raised when an order id is unknown to the firm."""


class InvalidOrderStateError(RepairFirmError):
    """Raised when a stage or order transition is not allowed."""


class EstimateExceededError(RepairFirmError):
    """Raised when a cost goes over the approved estimate."""


class WarrantyExpiredError(RepairFirmError):
    """Raised when a claim falls outside the warranty period."""


class PaymentError(RepairFirmError):
    """Raised when a payment or refund amount is not valid."""
