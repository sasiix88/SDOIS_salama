"""Tests that all twelve custom exceptions work as expected."""

import pytest

from src.clients.repair_request import RepairRequest
from src.exceptions import (DeviceNotSupportedError, EstimateExceededError,
                            InsufficientQualificationError, InvalidClientDataError,
                            InvalidOrderStateError, InvalidPartError,
                            OrderNotFoundError, PartOutOfStockError, PaymentError,
                            RepairFirmError, TechnicianNotAvailableError,
                            WarrantyExpiredError)
from src.finance.invoice import Invoice
from src.parts.part_category import PartCategory
from src.parts.spare_part import SparePart
from src.parts.stock_item import StockItem
from src.workflow.estimate import Estimate


def test_all_exceptions_share_base():
    """Every custom error derives from RepairFirmError."""
    errors = [DeviceNotSupportedError, EstimateExceededError,
              InsufficientQualificationError, InvalidClientDataError,
              InvalidOrderStateError, InvalidPartError, OrderNotFoundError,
              PartOutOfStockError, PaymentError, TechnicianNotAvailableError,
              WarrantyExpiredError]
    for error in errors:
        assert issubclass(error, RepairFirmError)
    assert len(errors) + 1 == 12


def test_invalid_client_data_error(contact, address, loyalty, today):
    """Empty client names raise the client data error."""
    from src.clients.client import Client
    with pytest.raises(InvalidClientDataError):
        Client(1, "", contact, address, today, loyalty)


def test_device_not_supported_error(firm, client, today):
    """Unsupported devices cannot become orders."""
    from src.clients.television import Television
    television = Television(1, "LG", "tv", "SN", today, today, 55.0, "LCD", True)
    request = RepairRequest(1, client, television, "broken", "normal", today)
    request.approve()
    with pytest.raises(DeviceNotSupportedError):
        firm.open_order(1, request, today)


def test_technician_not_available_error(firm, client, phone, technician, schedule, today):
    """Nobody free means the assignment fails."""
    firm.register_client(client)
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    order = firm.open_order(1, request, today)
    schedule.request_vacation(today)
    with pytest.raises(TechnicianNotAvailableError):
        firm.assign_best_technician(order, [technician], {technician: schedule}, today)


def test_insufficient_qualification_error(contact, order, laptop, today):
    """Technicians cannot work outside their skills."""
    from src.staff.qualification import Qualification
    from src.staff.technician import Technician
    narrow = Qualification("senior", ["phone"], today.replace(year=2027), "ACME")
    technician = Technician(1, "Sam", today.replace(year=2024), 800.0,
                            contact, narrow, "phone")
    with pytest.raises(InsufficientQualificationError):
        technician.take_order(order, laptop, today)


def test_part_out_of_stock_error():
    """Reserving past the free stock fails."""
    part = SparePart(1, "screen", PartCategory("screens", "", False), 10.0, ["m"])
    with pytest.raises(PartOutOfStockError):
        StockItem(part, 1, 0, "A1").reserve(2)


def test_invalid_part_error_in_estimate(order, phone):
    """Estimates refuse parts that do not fit."""
    part = SparePart(1, "screen", PartCategory("screens", "", False), 10.0, ["iphone 15"])
    item = StockItem(part, 5, 1, "A1")
    estimate = Estimate(1, order, 1.0, 10.0, 100.0, order.opened_at)
    with pytest.raises(InvalidPartError):
        estimate.add_part(item)


def test_order_not_found_error(firm, today):
    """Closing an unknown order fails."""
    with pytest.raises(OrderNotFoundError):
        firm.close_order(1, today)


def test_invalid_order_state_error(order, today):
    """Advancing a done order fails."""
    for _ in range(4):
        order.advance_stage(today)
    with pytest.raises(InvalidOrderStateError):
        order.advance_stage(today)


def test_estimate_exceeded_error(order, today):
    """Invoices cannot go over the approved estimate."""
    estimate = Estimate(1, order, 2.0, 20.0, 1000.0, today)
    order.estimate = estimate
    invoice = Invoice(1, order, today, today)
    with pytest.raises(EstimateExceededError):
        invoice.add_item("work", 100.0)


def test_warranty_expired_error(order, today):
    """Late warranty claims are refused."""
    from src.finance.warranty_claim import WarrantyClaim
    from src.finance.warranty_policy import WarrantyPolicy
    policy = WarrantyPolicy(1, 1, True, True, 1)
    late = WarrantyClaim(1, order.request.device, policy,
                         today, today.replace(year=2030), "late")
    with pytest.raises(WarrantyExpiredError):
        late.file()


def test_payment_error(order, today):
    """Payments must match the invoice total."""
    from src.finance.payment import Payment
    estimate = Estimate(1, order, 2.0, 20.0, 1000.0, today)
    order.estimate = estimate
    invoice = Invoice(1, order, today, today)
    invoice.add_item("work", 40.0)
    with pytest.raises(PaymentError):
        Payment(1, invoice, 39.0, "card", today).process()


def test_repair_firm_error_is_an_exception():
    """The base error is a real exception."""
    with pytest.raises(RepairFirmError):
        raise RepairFirmError("plain failure")
