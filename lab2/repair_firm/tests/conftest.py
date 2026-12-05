"""Shared test fixtures for the repair firm tests."""

import pytest

from src.clients.address import Address
from src.clients.client import Client
from src.clients.contact_info import ContactInfo
from src.clients.laptop import Laptop
from src.clients.phone import Phone
from src.clients.repair_request import RepairRequest
from src.finance.loyalty_program import LoyaltyProgram
from src.firm.repair_catalog import RepairCatalog
from src.firm.repair_firm import RepairFirm
from src.staff.qualification import Qualification
from src.staff.technician import Technician
from src.staff.work_schedule import WorkSchedule
from src.workflow.price_list import PriceList
from src.workflow.repair_stage import RepairStage

TODAY = pytest.importorskip("datetime").date(2026, 12, 5)


@pytest.fixture
def today():
    """The fixed 'today' used across all tests."""
    return TODAY


@pytest.fixture
def contact():
    """A valid email contact."""
    return ContactInfo("+1234567", "alex@example.com", "email")


@pytest.fixture
def address():
    """A plain city address."""
    return Address("Minsk", "Main St", "1", "2", "220000")


@pytest.fixture
def loyalty():
    """A fresh bronze loyalty account."""
    return LoyaltyProgram("bronze", 0, 0.05)


@pytest.fixture
def client(contact, address, loyalty):
    """A registered client."""
    return Client(1, "Alex", contact, address, TODAY, loyalty)


@pytest.fixture
def phone():
    """A phone device."""
    return Phone(1, "Samsung", "galaxy s21", "SN-1",
                 TODAY.replace(year=2024), TODAY.replace(year=2025),
                 6.2, "Android", False)


@pytest.fixture
def laptop():
    """A laptop device."""
    return Laptop(2, "Lenovo", "thinkpad t14", "SN-2",
                  TODAY.replace(year=2024), TODAY.replace(year=2025),
                  "i5", 16, "SSD")


@pytest.fixture
def qualification():
    """A valid senior qualification for phones and laptops."""
    return Qualification("senior", ["phone", "laptop"], TODAY.replace(year=2027), "ACME")


@pytest.fixture
def technician(contact, qualification):
    """A phone technician."""
    return Technician(1, "Sam", TODAY.replace(year=2024), 800.0,
                      contact, qualification, "phone")


@pytest.fixture
def schedule(technician):
    """The technician's work schedule."""
    return WorkSchedule(technician)


@pytest.fixture
def firm():
    """A firm that repairs phones and laptops."""
    prices = PriceList(TODAY, {"phone": 20.0, "laptop": 35.0},
                        {"diagnostics": 10.0})
    catalog = RepairCatalog(prices)
    catalog.supported_types.extend(["phone", "laptop"])
    return RepairFirm("QuickFix", catalog)


@pytest.fixture
def order(firm, client, phone):
    """An open order with three stages."""
    request = RepairRequest(1, client, phone, "screen cracked", "normal", TODAY)
    client.submit_request(request)
    request.approve()
    order = firm.open_order(1, request, TODAY)
    order.stages = [RepairStage("diagnosis"), RepairStage("repair"),
                    RepairStage("testing")]
    return order
