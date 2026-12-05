"""Tests for the quality package."""

import pytest

from src.exceptions import RepairFirmError
from src.quality.complaint import Complaint
from src.quality.notification_service import NotificationService
from src.quality.notification_template import NotificationTemplate
from src.quality.review import Review
from src.quality.service_quality_monitor import ServiceQualityMonitor
from src.quality.technician_scorecard import TechnicianScorecard


@pytest.fixture
def review(order, today):
    """A five star review."""
    return Review(1, order, 5, "fast and neat", today)


def test_review_positive(review, order, today):
    """Four stars and up count as positive."""
    assert review.is_positive()
    low = Review(2, order, 2, "slow", today)
    assert not low.is_positive()


def test_review_edit_comment(review):
    """The comment can be replaced."""
    review.edit_comment("actually great")
    assert review.comment == "actually great"


def test_review_rejects_bad_rating(order, today):
    """Ratings outside one to five are refused."""
    with pytest.raises(RepairFirmError):
        Review(1, order, 0, "nope", today)
    with pytest.raises(RepairFirmError):
        Review(1, order, 6, "nope", today)


def test_complaint_lifecycle(client, order, today):
    """A complaint goes new, open, resolved."""
    complaint = Complaint(1, client, order, "screen worse than before")
    assert complaint.days_open(today) == 0
    complaint.open(today)
    assert complaint.status == "open"
    assert complaint.days_open(today.replace(day=8)) == 3
    complaint.resolve()
    assert complaint.status == "resolved"


def test_complaint_resolve_without_open(client, order):
    """Only open complaints can be resolved."""
    complaint = Complaint(1, client, order, "grumble")
    with pytest.raises(RepairFirmError):
        complaint.resolve()


def test_complaint_escalate(client, order, technician, today):
    """A complaint can be handed to a manager."""
    complaint = Complaint(1, client, order, "grumble")
    complaint.open(today)
    complaint.escalate(technician)
    assert complaint.assigned_to is technician


def test_template_render():
    """Placeholders are filled with the given values."""
    template = NotificationTemplate("pickup", "sms", "hi {name}, order {order} ready")
    template.add_placeholder("name")
    template.add_placeholder("order")
    text = template.render({"name": "Alex", "order": "1"})
    assert text == "hi Alex, order 1 ready"
    assert template.placeholders == ["name", "order"]


def test_notification_service_send(client, review, order, today):
    """Templates are rendered and queued in the outbox."""
    service = NotificationService()
    service.templates["pickup"] = NotificationTemplate(
        "pickup", "sms", "hi {name}, order {order} ready")
    message = service.notify_ready_for_pickup(client, order)
    assert "hi Alex, order 1 ready" == message
    assert message in service.outbox[0]


def test_notification_unknown_template(client):
    """Unknown templates are refused."""
    service = NotificationService()
    with pytest.raises(RepairFirmError):
        service.send("missing", client, {})


def test_notification_broadcast(client, today, contact, address, loyalty):
    """A promo goes to every client."""
    from src.clients.client import Client
    service = NotificationService()
    second = Client(2, "Boris", contact, address, today, loyalty)
    service.broadcast_promo([client, second], "20% off in december")
    assert len(service.outbox) == 2
    assert "20% off in december" in service.outbox[0]


def test_scorecard_efficiency(technician):
    """Efficiency is jobs minus rework, never negative."""
    card = TechnicianScorecard(technician, "2026-12")
    assert card.efficiency() == 0.0
    card.jobs_done = 10
    card.rework_count = 3
    assert card.efficiency() == 7.0
    assert card.rework_rate() == 0.3
    card.rework_count = 12
    assert card.efficiency() == 0.0
    assert card.rework_rate() == 1.2


def test_scorecard_rating(technician, order, today):
    """The mean rating of a technician's reviews."""
    card = TechnicianScorecard(technician, "2026-12")
    assert card.rating([]) == 0.0
    reviews = [Review(1, order, 5, "a", today), Review(2, order, 3, "b", today)]
    assert card.rating(reviews) == 4.0


def test_monitor_averages(review, client, order, technician, today):
    """The monitor aggregates reviews and complaints."""
    monitor = ServiceQualityMonitor("2026-12")
    assert monitor.average_rating() == 0.0
    monitor.reviews.extend([review, Review(2, order, 3, "ok", today)])
    assert monitor.average_rating() == 4.0
    assert monitor.worst_rating() is monitor.reviews[1]
    complaint = Complaint(1, client, order, "grumble")
    monitor.complaints.append(complaint)
    assert monitor.complaints_ratio(2) == 0.5
    assert monitor.complaints_ratio(0) == 0.0
    card = TechnicianScorecard(technician, "2026-12")
    card.jobs_done = 5
    assert monitor.top_technician([card]) is technician
    assert monitor.top_technician([]) is None
