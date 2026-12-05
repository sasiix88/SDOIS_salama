"""Tests for the parts package."""

import pytest

from src.exceptions import InvalidPartError, PartOutOfStockError, RepairFirmError
from src.parts.inventory_auditor import InventoryAuditor
from src.parts.part_category import PartCategory
from src.parts.purchase_order import PurchaseOrder
from src.parts.shipment import Shipment
from src.parts.spare_part import SparePart
from src.parts.stock_item import StockItem
from src.parts.supplier import Supplier
from src.parts.warehouse import Warehouse
from src.staff.employee import Employee


@pytest.fixture
def category():
    """A part category."""
    return PartCategory("screens", "phone and laptop screens", False)


@pytest.fixture
def part(category):
    """A spare phone screen."""
    return SparePart(1, "phone screen", category, 60.0, ["galaxy s21"])


@pytest.fixture
def stock_item(part):
    """Five screens on the shelf."""
    return StockItem(part, 5, 2, "A1")


@pytest.fixture
def warehouse(address, stock_item):
    """A warehouse holding one stock item."""
    warehouse = Warehouse(1, address, 10)
    warehouse.add_stock(stock_item)
    return warehouse


def test_part_compatibility(part, phone):
    """Parts only fit the models from their list."""
    assert part.is_compatible(phone)
    incompatible = SparePart(2, "other screen", part.category, 10.0, ["iphone 15"])
    assert not incompatible.is_compatible(phone)


def test_part_markup(part):
    """The client price carries the firm markup."""
    assert part.price_with_markup() == 72.0


def test_category_registers_parts(category, part):
    """A category collects its parts and knows if it is restricted."""
    category.register_part(part)
    assert category.parts == [part]
    assert not category.is_restricted()
    assert PartCategory("coolants", "fridge gas", True).is_restricted()


def test_stock_reserve_and_release(stock_item):
    """Reserving lowers availability, releasing gives it back."""
    stock_item.reserve(3)
    assert stock_item.available() == 2
    stock_item.release(1)
    assert stock_item.available() == 3


def test_stock_reserve_too_much(stock_item):
    """Reserving more than the free stock fails."""
    with pytest.raises(PartOutOfStockError):
        stock_item.reserve(6)


def test_stock_restock_and_minimum(stock_item):
    """Restocking refills the shelf and clears the minimum warning."""
    stock_item.reserve(4)
    assert stock_item.below_minimum()
    stock_item.restock(10)
    assert not stock_item.below_minimum()


def test_warehouse_add_and_find(warehouse, stock_item, part):
    """Stock can be added and found by its part."""
    assert warehouse.find_stock_item(part) is stock_item
    other = SparePart(9, "battery", part.category, 30.0, ["galaxy s21"])
    assert warehouse.find_stock_item(other) is None


def test_warehouse_totals(warehouse, stock_item):
    """Totals count units and money."""
    assert warehouse.total_parts() == 5
    assert warehouse.total_value() == 300.0


def test_warehouse_full(address):
    """A full warehouse refuses new stock."""
    small = Warehouse(1, address, 1)
    category = PartCategory("screens", "screens", False)
    part = SparePart(1, "screen", category, 10.0, ["galaxy s21"])
    small.add_stock(StockItem(part, 1, 0, "A1"))
    with pytest.raises(RepairFirmError):
        small.add_stock(StockItem(part, 1, 0, "A2"))


def test_supplier_order_part(part, today):
    """Suppliers only sell parts from their own catalog."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    order = supplier.order_part(part, 2, today)
    assert order.items[part] == 2
    outside = SparePart(9, "other", part.category, 5.0, ["galaxy s21"])
    with pytest.raises(InvalidPartError):
        supplier.order_part(outside, 1, today)


def test_supplier_scores(part, today):
    """The rating adjusts inside its bounds."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    assert supplier.reliability_score() == 4.2
    supplier.adjust_rating(1.0)
    assert supplier.rating == 5.0
    supplier.adjust_rating(-9.0)
    assert supplier.rating == 0.0


def test_purchase_order_lifecycle(part, today):
    """A purchase order goes draft, confirmed, received."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    order = supplier.order_part(part, 2, today)
    assert order.total_cost() == 120.0
    order.confirm()
    assert order.status == "confirmed"
    assert order.expected_at == today.replace(day=8)
    order.mark_received()
    assert order.status == "received"


def test_purchase_order_confirm_twice(part, today):
    """Only draft orders can be confirmed."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    order = supplier.order_part(part, 1, today)
    order.confirm()
    with pytest.raises(RepairFirmError):
        order.confirm()


def test_purchase_order_receive_without_confirm(part, today):
    """Receiving before confirming fails."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    order = supplier.order_part(part, 1, today)
    with pytest.raises(RepairFirmError):
        order.mark_received()


def test_shipment_delivery_and_lateness(part, today):
    """A shipment closes its order and knows if it is late."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    purchase = supplier.order_part(part, 1, today)
    purchase.confirm()
    shipment = Shipment(1, purchase, "DPD", "TR-1")
    assert shipment.is_late(today.replace(day=10))
    shipment.mark_delivered(today.replace(day=6))
    assert not shipment.is_late(today.replace(day=10))
    assert purchase.status == "received"


def test_shipment_without_expected_date(part, today):
    """An unconfirmed order has no lateness."""
    supplier = Supplier(1, "PartsCo", 4.5, 3)
    supplier.catalog.append(part)
    purchase = supplier.order_part(part, 1, today)
    shipment = Shipment(1, purchase, "DPD", "TR-1")
    assert not shipment.is_late(today)


def test_inventory_auditor(contact, today, warehouse, stock_item, part):
    """The auditor compares counted and book stock."""
    employee = Employee(1, "Aud", today, 100.0, contact)
    auditor = InventoryAuditor(employee, warehouse, today)
    assert auditor.count_discrepancies({part: 4}) == 1
    assert auditor.count_discrepancies({part: 5}) == 0
    assert auditor.valuation() == 300.0
    auditor.log_finding("one screen missing")
    assert auditor.notes == ["one screen missing"]
