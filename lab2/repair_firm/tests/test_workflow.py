"""Tests for the workflow package."""

from datetime import date

import pytest

from src.exceptions import InvalidOrderStateError, InvalidPartError
from src.finance.discount import Discount
from src.parts.part_category import PartCategory
from src.parts.spare_part import SparePart
from src.parts.stock_item import StockItem
from src.workflow.estimate import Estimate
from src.workflow.job_record import JobRecord
from src.workflow.price_list import PriceList
from src.workflow.repair_stage import RepairStage

TODAY = date(2026, 12, 5)


@pytest.fixture
def estimate(order):
    """A simple labor-only estimate."""
    return Estimate(1, order, 2.0, 20.0, 1000.0, TODAY)


@pytest.fixture
def stock_item():
    """A stocked phone screen."""
    category = PartCategory("screens", "screens", False)
    part = SparePart(1, "phone screen", category, 60.0, ["galaxy s21"])
    return StockItem(part, 5, 2, "A1")


def test_stage_start_and_complete(today):
    """A stage moves pending, in progress, done."""
    stage = RepairStage("diagnosis")
    stage.start(today)
    assert stage.status == "in_progress"
    stage.complete(today)
    assert stage.status == "done"


def test_stage_cannot_start_twice(today):
    """A started stage cannot start again."""
    stage = RepairStage("diagnosis")
    stage.start(today)
    with pytest.raises(InvalidOrderStateError):
        stage.start(today)


def test_stage_cannot_complete_before_start(today):
    """A pending stage cannot be completed."""
    with pytest.raises(InvalidOrderStateError):
        RepairStage("diagnosis").complete(today)


def test_stage_notes():
    """Notes are collected on the stage."""
    stage = RepairStage("repair")
    stage.add_note("replaced the flex cable")
    assert stage.notes == ["replaced the flex cable"]


def test_order_moves_through_stages(order, today):
    """Three stages need four advances to finish."""
    order.advance_stage(today)
    assert order.current_stage().name == "diagnosis"
    order.advance_stage(today)
    order.advance_stage(today)
    order.advance_stage(today)
    assert order.is_finished()
    assert order.status == "done"
    assert order.current_stage() is None


def test_order_days_open(order, today):
    """Days open counts from the open date."""
    assert order.days_open(today) == 0
    assert order.days_open(today.replace(day=8)) == 3


def test_order_advance_without_stages(firm, client, phone, today):
    """An order without stages cannot advance."""
    from src.clients.repair_request import RepairRequest
    request = RepairRequest(1, client, phone, "broken", "normal", today)
    request.approve()
    empty = firm.open_order(2, request, today)
    with pytest.raises(InvalidOrderStateError):
        empty.advance_stage(today)


def test_order_advance_after_done(order, today):
    """A finished order cannot advance further."""
    for _ in range(4):
        order.advance_stage(today)
    with pytest.raises(InvalidOrderStateError):
        order.advance_stage(today)


def test_order_set_technician(order, technician):
    """The technician can be linked to the order."""
    order.set_technician(technician)
    assert order.technician is technician


def test_estimate_total(estimate):
    """The total is labor hours times the rate."""
    assert estimate.compute_total() == 40.0


def test_estimate_with_part(estimate, order, stock_item):
    """Parts add their marked up price to the total."""
    estimate.add_part(stock_item)
    order.estimate = estimate
    assert estimate.compute_total() == 112.0


def test_estimate_add_incompatible_part(estimate, stock_item, laptop):
    """Parts that do not fit the device are refused."""
    stock_item.part.compatible_models = ["iphone 15"]
    with pytest.raises(InvalidPartError):
        estimate.add_part(stock_item)


def test_estimate_discount(estimate):
    """A valid discount lowers the total."""
    discount = Discount("WELCOME10", 10.0, estimate.created_at, 0.0)
    estimate.apply_discount(discount)
    assert estimate.compute_total() == 36.0


def test_estimate_expired_discount(estimate):
    """An expired discount does not apply."""
    discount = Discount("OLD", 10.0, date(2026, 1, 1), 0.0)
    estimate.apply_discount(discount)
    assert estimate.compute_total() == 40.0


def test_estimate_discount_needs_minimum(estimate):
    """A discount under its minimum total does not apply."""
    discount = Discount("BIG50", 50.0, estimate.created_at, 100.0)
    estimate.apply_discount(discount)
    assert estimate.compute_total() == 40.0


def test_estimate_budget(estimate):
    """The estimate knows when it goes over the budget."""
    assert not estimate.exceeds_budget()
    estimate.client_budget = 10.0
    assert estimate.exceeds_budget()


def test_price_list_costs(today):
    """Labor and service fees come from the list."""
    prices = PriceList(today, {"phone": 20.0}, {"diagnostics": 10.0})
    assert prices.labor_cost("phone", 2.0) == 40.0
    assert prices.labor_cost("television", 2.0) == 0.0
    assert prices.service_fee("diagnostics") == 10.0
    assert prices.service_fee("unknown") == 0.0
    assert prices.is_current(today)
    assert not prices.is_current(today.replace(year=2025))


def test_job_record_billing(order, technician, today):
    """Billable records charge labor, free ones charge nothing."""
    prices = PriceList(today, {"phone": 20.0}, {"diagnostics": 10.0})
    billable = JobRecord(1, order, technician, "screen swap", 2.0, today)
    free = JobRecord(2, order, technician, "warranty recheck", 1.0, today, False)
    assert billable.billable_amount(prices) == 40.0
    assert billable.is_billable()
    assert free.billable_amount(prices) == 0.0
    assert not free.is_billable()
