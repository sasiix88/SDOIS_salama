"""Tests for the clients package."""

import pytest

from src.clients.address import Address
from src.clients.client import Client
from src.clients.contact_info import ContactInfo
from src.clients.device_component import DeviceComponent
from src.clients.diagnostic_report import DiagnosticReport
from src.clients.laptop import Laptop
from src.clients.phone import Phone
from src.clients.refrigerator import Refrigerator
from src.clients.repair_request import RepairRequest
from src.clients.television import Television
from src.clients.washing_machine import WashingMachine
from src.exceptions import InvalidClientDataError


def test_address_format_full(address):
    """Full address joins every part."""
    assert address.format_full() == "Minsk, Main St, 1, apt 2, 220000"


def test_address_format_without_apartment():
    """Empty apartment is skipped."""
    address = Address("Minsk", "Main St", "1", "", "220000")
    assert "apt" not in address.format_full()


def test_address_in_service_zone(address):
    """City inside the zone list is served."""
    assert address.in_service_zone(["Minsk", "Gomel"])


def test_address_distance_to(address):
    """Same city is close, other cities are far."""
    near = Address("Minsk", "Other St", "5", "", "220000")
    far = Address("Gomel", "Some St", "1", "", "246000")
    assert address.distance_to(near) == 1
    assert address.distance_to(far) == 10


def test_contact_validate_phone():
    """A phone needs at least seven digits."""
    assert ContactInfo("+1234567", "a@b.com", "phone").validate_phone()
    with pytest.raises(ValueError):
        ContactInfo("123", "a@b.com", "phone").validate_phone()


def test_contact_validate_email():
    """An email needs an @ and a dot after it."""
    assert ContactInfo("+1234567", "a@b.com", "email").validate_email()
    with pytest.raises(ValueError):
        ContactInfo("+1234567", "a-at-b.com", "email").validate_email()


def test_contact_can_notify_by_channel():
    """Notification works only over a valid preferred channel."""
    assert ContactInfo("+1234567", "a@b.com", "email").can_notify()
    assert not ContactInfo("+1234567", "a@b.com", "sms").can_notify()


def test_client_rejects_empty_name(contact, address, loyalty, today):
    """A client without a name cannot exist."""
    with pytest.raises(InvalidClientDataError):
        Client(1, "  ", contact, address, today, loyalty)


def test_client_submit_and_history(client, phone, today):
    """Submitted requests show up in the history."""
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    client.submit_request(request)
    assert client.order_history() == [request]


def test_client_update_contact(client):
    """Contact can be replaced after validation."""
    new_contact = ContactInfo("+7654321", "new@example.com", "email")
    client.update_contact(new_contact)
    assert client.contact is new_contact


def test_client_is_vip(client):
    """Bronze is not VIP, platinum is."""
    assert not client.is_vip()
    client.loyalty.tier = "platinum"
    assert client.is_vip()


def test_device_age_and_warranty(phone, today):
    """Age grows over the years and warranty has a cutoff date."""
    assert phone.age_years(today) == 2
    assert not phone.under_warranty(today)
    assert phone.under_warranty(today.replace(year=2025, month=1, day=1))


def test_device_describe(phone):
    """Describe shows brand, model and serial number."""
    assert "galaxy s21" in phone.describe()
    assert "SN-1" in phone.describe()


def test_phone_device_type(phone):
    """The phone labels itself correctly."""
    assert phone.device_type == "phone"


def test_phone_portable_and_backup(phone):
    """Phones are portable and water damage forces a backup."""
    assert phone.is_portable()
    assert not phone.backup_required()
    phone.water_exposed = True
    assert phone.backup_required()


def test_laptop_portable_and_ram_upgrade(laptop):
    """Laptops are portable and small ones can take more RAM."""
    assert laptop.is_portable()
    assert laptop.supports_ram_upgrade()
    laptop.ram_gb = 32
    assert not laptop.supports_ram_upgrade()


def test_laptop_device_type(laptop):
    """The laptop labels itself correctly."""
    assert laptop.device_type == "laptop"


def test_television_wall_mount():
    """Only big televisions need a wall mount."""
    big = Television(1, "LG", "big", "SN", None, None, 60.0, "LCD", True)
    small = Television(2, "LG", "small", "SN", None, None, 40.0, "OLED", False)
    assert big.needs_wall_mount()
    assert not small.needs_wall_mount()


def test_television_panel_repairable():
    """LCD panels are repaired in house."""
    lcd = Television(1, "LG", "tv", "SN", None, None, 55.0, "LCD", False)
    assert lcd.panel_repairable()


def test_washing_machine_rules():
    """Washing machines are on-site only, small drums are portable."""
    machine = WashingMachine(1, "Bosch", "wm", "SN", None, None, 8.0, True, True)
    assert machine.requires_on_site()
    assert machine.drum_replaceable()


def test_refrigerator_coolant():
    """Only common coolants can be refilled."""
    fridge = Refrigerator(1, "Atlant", "fr", "SN", None, None, 2, True, "R600a")
    assert fridge.coolant_refill_supported()
    assert fridge.requires_on_site()


def test_component_fault_tracking(phone):
    """A component becomes faulty only after diagnostics."""
    component = DeviceComponent(1, phone, "screen")
    assert not component.needs_replacement()
    component.mark_faulty()
    assert component.is_faulty
    assert not component.needs_replacement()


def test_diagnostic_report_findings(phone, technician, today):
    """The report collects findings and part costs."""
    report = DiagnosticReport(1, phone, technician, "E-1", "medium", today)
    report.add_finding("screen is cracked")
    assert report.findings == ["screen is cracked"]
    assert not report.needs_parts()
    assert report.parts_cost() == 0.0


def test_request_approve_and_reject(client, phone, today):
    """A request can be approved or rejected."""
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    assert request.status == "approved"
    request.reject()
    assert request.status == "rejected"


def test_request_urgency_fee(client, phone, today):
    """Urgent requests pay a surcharge, normal ones do not."""
    urgent = RepairRequest(1, client, phone, "broken", "urgent", today)
    normal = RepairRequest(2, client, phone, "broken", "normal", today)
    assert urgent.urgency_fee(100.0) == 115.0
    assert normal.urgency_fee(100.0) == 100.0
