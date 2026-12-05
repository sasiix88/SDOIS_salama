"""Tests for the firm package."""

import pytest

from src.clients.repair_request import RepairRequest
from src.exceptions import (DeviceNotSupportedError, InvalidOrderStateError,
                            OrderNotFoundError, TechnicianNotAvailableError)
from src.firm.branch_office import BranchOffice
from src.firm.fleet_vehicle import FleetVehicle
from src.firm.on_site_visit import OnSiteVisit
from src.firm.repair_catalog import RepairCatalog
from src.parts.warehouse import Warehouse
from src.staff.technician import Technician
from src.workflow.price_list import PriceList


def test_catalog_supports(firm, phone, laptop, today):
    """The catalog decides which devices are repaired."""
    assert firm.catalog.supports_device(phone)
    television = make_television()
    with pytest.raises(DeviceNotSupportedError):
        firm.open_order(1, make_request(make_television(), firm, today), today)
    assert not firm.catalog.supports_device(television)
    assert laptop.device_type == "laptop"


def make_television():
    """A television the firm cannot repair."""
    from src.clients.television import Television
    return Television(1, "LG", "tv-3000", "SN-9", None, None, 55.0, "LCD", True)


def make_request(device, firm, today):
    """A fresh approved request for a device."""
    client = firm.clients[0] if firm.clients else None
    request = RepairRequest(1, client, device, "broken", "normal", today)
    request.approve()
    return request


def test_firm_registers_clients(firm, client):
    """Clients are stored in the firm."""
    firm.register_client(client)
    assert firm.clients == [client]


def test_firm_open_order(firm, client, phone, today):
    """An approved request becomes an order."""
    firm.register_client(client)
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    order = firm.open_order(1, request, today)
    assert order in firm.orders
    assert order.status == "open"


def test_firm_assign_best_technician(firm, client, phone, technician, schedule, today):
    """The free qualified technician gets the order."""
    firm.register_client(client)
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    order = firm.open_order(1, request, today)
    chosen = firm.assign_best_technician(order, [technician], {technician: schedule}, today)
    assert chosen is technician
    assert order.technician is technician


def test_firm_assign_technician_on_vacation(firm, client, phone, technician, schedule, today):
    """A technician on vacation cannot take the order."""
    firm.register_client(client)
    schedule.request_vacation(today)
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    order = firm.open_order(1, request, today)
    with pytest.raises(TechnicianNotAvailableError):
        firm.assign_best_technician(order, [technician], {technician: schedule}, today)


def test_firm_close_order_flow(firm, client, phone, technician, schedule, order, today):
    """A done order can be closed and archived."""
    firm.register_client(client)
    technician.take_order(order, phone, today)
    for _ in range(4):
        order.advance_stage(today)
    closed = firm.close_order(order.order_id, today)
    assert closed.closed_at == today
    assert technician.workload_count() == 0


def test_firm_close_unfinished_order(firm, order, today):
    """An open order cannot be closed."""
    with pytest.raises(InvalidOrderStateError):
        firm.close_order(order.order_id, today)


def test_firm_close_missing_order(firm, today):
    """Unknown order ids fail with a clear error."""
    with pytest.raises(OrderNotFoundError):
        firm.close_order(99, today)


def test_firm_monthly_summary(firm, client, order, today):
    """The summary counts clients, orders and finished orders."""
    firm.register_client(client)
    for _ in range(4):
        order.advance_stage(today)
    assert firm.monthly_summary() == "QuickFix: 1 clients, 1 orders, 1 finished"


def test_branch_office(address, technician, today):
    """A branch keeps staff, vans and a warehouse."""
    from src.parts.part_category import PartCategory
    from src.parts.spare_part import SparePart
    from src.parts.stock_item import StockItem
    category = PartCategory("screens", "screens", False)
    part = SparePart(1, "screen", category, 10.0, ["galaxy s21"])
    warehouse = Warehouse(1, address, 10)
    warehouse.add_stock(StockItem(part, 5, 2, "A1"))
    branch = BranchOffice(1, address, warehouse)
    branch.add_employee(technician)
    assert branch.headcount() == 1
    van = FleetVehicle("AB-1234", "Ford Transit")
    branch.vehicles.append(van)
    assert branch.available_vehicles() == [van]
    van.assign(technician)
    assert branch.available_vehicles() == []


def test_fleet_vehicle_service(address, technician, today):
    """Vans log trips and need service after the interval."""
    van = FleetVehicle("AB-1234", "Ford Transit")
    assert van.needs_service(today)
    van.last_service_at = today
    assert not van.needs_service(today)
    van.last_service_at = today.replace(month=6)
    assert van.needs_service(today)
    assert "Minsk" in van.log_trip(40, address)
    assert van.mileage == 40


def test_on_site_visit_lifecycle(order, address, today):
    """The visit moves scheduled, confirmed, in progress, done."""
    van = FleetVehicle("AB-1234", "Ford Transit")
    visit = OnSiteVisit(1, order, van, address, today)
    with pytest.raises(InvalidOrderStateError):
        visit.start()
    visit.schedule()
    with pytest.raises(InvalidOrderStateError):
        visit.schedule()
    visit.start()
    with pytest.raises(InvalidOrderStateError):
        visit.start()
    visit.complete()
    assert visit.status == "done"


def test_on_site_visit_emergency(order, address, today):
    """Urgent requests make the visit an emergency."""
    order.request.urgency = "urgent"
    van = FleetVehicle("AB-1234", "Ford")
    visit = OnSiteVisit(1, order, van, address, today)
    assert visit.is_emergency()
    order.request.urgency = "normal"
    assert not visit.is_emergency()


def test_catalog_services(today):
    """The catalog sells named services from the price list."""
    prices = PriceList(today, {"phone": 20.0}, {"diagnostics": 10.0})
    catalog = RepairCatalog(prices)
    catalog.add_service("diagnostics")
    assert catalog.service_names == ["diagnostics"]
    assert catalog.service_price("diagnostics") == 10.0
    assert catalog.service_price("unknown") == 0.0
