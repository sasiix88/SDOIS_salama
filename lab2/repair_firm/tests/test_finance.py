"""Tests for the finance package."""

import pytest

from src.exceptions import (EstimateExceededError, PaymentError,
                             WarrantyExpiredError)
from src.finance.bookkeeping import Bookkeeping
from src.finance.discount import Discount
from src.finance.invoice import Invoice
from src.finance.loyalty_program import LoyaltyProgram
from src.finance.payment import Payment
from src.finance.refund import Refund
from src.finance.warranty_claim import WarrantyClaim
from src.finance.warranty_policy import WarrantyPolicy
from src.staff.manager import Manager


@pytest.fixture
def invoice(order, today):
    """An invoice for the fixture order."""
    return Invoice(1, order, today, today.replace(day=20))


@pytest.fixture
def paid_invoice(order, estimate, today):
    """An invoice with one paid line."""
    invoice = Invoice(1, order, today, today.replace(day=20))
    order.estimate = estimate
    invoice.add_item("repair work", 40.0)
    return invoice


@pytest.fixture
def estimate(order, today):
    """A labor-only estimate."""
    from src.workflow.estimate import Estimate
    return Estimate(1, order, 2.0, 20.0, 1000.0, today)


@pytest.fixture
def policy():
    """A six month warranty with two claims."""
    return WarrantyPolicy(1, 6, True, True, 2)


def test_discount_applies(today):
    """A discount needs a big enough total and a valid date."""
    discount = Discount("WELCOME10", 10.0, today, 50.0)
    assert discount.applies_to(60.0, today)
    assert not discount.applies_to(40.0, today)
    assert not discount.applies_to(60.0, today.replace(year=2027))


def test_discount_effective_percent(today):
    """The percent is capped at one hundred."""
    assert Discount("ALL", 150.0, today, 0).effective_percent() == 100.0


def test_loyalty_points():
    """Points are earned per unit and redeemed for money."""
    loyalty = LoyaltyProgram("bronze", 0, 0.05)
    loyalty.earn(90.5)
    assert loyalty.points == 90
    assert loyalty.redeem(50) == 2.5
    assert loyalty.points == 40
    assert loyalty.redeem(500) == 2.0
    assert loyalty.points_value() == 0.0


def test_invoice_add_item(invoice):
    """Line items stack up in the total."""
    invoice.add_item("repair work", 40.0)
    invoice.add_item("diagnostics", 10.0)
    assert invoice.compute_total() == 50.0


def test_invoice_rejects_item_over_estimate(order, estimate, invoice):
    """Items over the approved estimate are refused."""
    order.estimate = estimate
    invoice.add_item("repair work", 30.0)
    with pytest.raises(EstimateExceededError):
        invoice.add_item("extra work", 20.0)


def test_invoice_mark_paid_once(paid_invoice):
    """An invoice is paid only once."""
    paid_invoice.mark_paid()
    with pytest.raises(PaymentError):
        paid_invoice.mark_paid()


def test_invoice_overdue(paid_invoice, today):
    """Unpaid invoices turn overdue after the due date."""
    assert not paid_invoice.is_overdue(today)
    assert paid_invoice.is_overdue(today.replace(year=2027))


def test_payment_process(order, paid_invoice, today):
    """A matching payment closes the invoice."""
    payment = Payment(1, paid_invoice, 40.0, "card", today)
    payment.process()
    assert paid_invoice.status == "paid"
    assert paid_invoice.payments == [payment]
    assert payment.verify_amount()


def test_payment_wrong_amount(paid_invoice, today):
    """A wrong amount is refused."""
    payment = Payment(1, paid_invoice, 30.0, "card", today)
    with pytest.raises(PaymentError):
        payment.process()


def test_refund_needs_approval(paid_invoice, today):
    """Unapproved refunds cannot be paid out."""
    payment = Payment(1, paid_invoice, 40.0, "card", today)
    refund = Refund(1, payment, "double charge", 10.0)
    with pytest.raises(PaymentError):
        refund.execute()


def test_refund_too_large(order, paid_invoice, today, contact):
    """Refunds above the payment are refused."""
    payment = Payment(1, paid_invoice, 40.0, "card", today)
    manager = Manager(1, "Mary", today, 1200.0, contact, "repairs", 200.0)
    refund = Refund(1, payment, "double charge", 50.0)
    refund.approve(manager)
    with pytest.raises(PaymentError):
        refund.execute()


def test_refund_approved(order, paid_invoice, today, contact):
    """An approved refund below the payment goes through."""
    payment = Payment(1, paid_invoice, 40.0, "card", today)
    manager = Manager(1, "Mary", today, 1200.0, contact, "repairs", 200.0)
    refund = Refund(1, payment, "double charge", 10.0)
    refund.approve(manager)
    assert refund.execute()
    assert refund.approved_by is manager


def test_bookkeeping_ledger(paid_invoice, today):
    """Income and refunds net into the monthly revenue."""
    books = Bookkeeping("2026-12", 20.0)
    payment = Payment(1, paid_invoice, 40.0, "card", today)
    books.record_payment(payment)
    assert books.monthly_revenue() == 40.0
    books.record_entry("refund", 10.0)
    assert books.monthly_revenue() == 30.0
    assert books.taxable_amount() == 24.0


def test_warranty_policy_rules(policy, phone, today):
    """The firm warranty covers young devices and counts claims."""
    assert policy.covers_device(phone, today)
    assert policy.expires_on(today) == today.replace(year=2027, month=6)
    assert policy.remaining_claims() == 2
    old_phone = phone
    old_phone.purchase_date = today.replace(year=2000)
    assert not policy.covers_device(old_phone, today)


def test_warranty_claim_file(order, policy, today):
    """A valid claim is opened and uses up one claim slot."""
    order.advance_stage(today)
    order.advance_stage(today)
    order.advance_stage(today)
    order.advance_stage(today)
    claim = WarrantyClaim(1, order.request.device, policy,
                          order.closed_at, today, "still dark")
    claim.file()
    assert claim.status == "open"
    assert policy.claims_used == 1


def test_warranty_claim_expired(order, policy, today):
    """A claim filed too late is refused."""
    claim = WarrantyClaim(1, order.request.device, policy,
                          today, today.replace(year=2027, month=7), "late")
    with pytest.raises(WarrantyExpiredError):
        claim.file()


def test_warranty_claim_no_slots_left(order, policy, today):
    """A policy without remaining claims is refused."""
    policy.claims_used = 2
    claim = WarrantyClaim(1, order.request.device, policy,
                          today, today, "again")
    with pytest.raises(WarrantyExpiredError):
        claim.file()


def test_warranty_claim_decision(order, policy, today):
    """An open claim is approved or rejected."""
    claim = WarrantyClaim(1, order.request.device, policy, today, today, "noise")
    claim.file()
    claim.approve()
    assert claim.status == "approved"
    other = WarrantyClaim(2, order.request.device, policy, today, today, "noise")
    other.file()
    other.reject("not covered")
    assert other.status == "rejected"


def test_warranty_claim_within_period(order, policy, today):
    """The period check compares the filing and expiry dates."""
    claim = WarrantyClaim(1, order.request.device, policy, today, today, "x")
    assert claim.within_period()
