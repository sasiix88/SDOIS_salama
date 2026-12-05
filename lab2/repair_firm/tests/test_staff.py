"""Tests for the staff package."""

import pytest

from src.exceptions import InsufficientQualificationError, RepairFirmError
from src.staff.employee import Employee
from src.staff.engineer import Engineer
from src.staff.hr_manager import HRManager
from src.staff.manager import Manager
from src.staff.receptionist import Receptionist
from src.staff.shift import Shift
from src.staff.technician import Technician
from src.staff.work_schedule import WorkSchedule


def test_employee_years_worked(contact, today):
    """Years worked count whole years since hiring."""
    employee = Employee(1, "Anna", today.replace(year=2020), 500.0, contact)
    assert employee.years_worked(today) == 6
    assert employee.compute_monthly_pay() == 500.0


def test_employee_anniversary_month(contact, today):
    """The anniversary is in the hire month."""
    employee = Employee(1, "Anna", today.replace(year=2020), 500.0, contact)
    assert employee.is_anniversary_month(today)


def test_engineer_designs_plan(contact, today):
    """The engineer turns a fault into a plan."""
    engineer = Engineer(1, "Eugene", today.replace(year=2020), 900.0,
                        contact, "phd")
    plan = engineer.design_repair_plan("dead motherboard")
    assert "dead motherboard" in plan
    assert engineer.current_project == "dead motherboard"


def test_engineer_signs_off_report(contact, today, phone, technician):
    """Signing off adds a finding to the report."""
    from src.clients.diagnostic_report import DiagnosticReport
    engineer = Engineer(1, "Eugene", today.replace(year=2020), 900.0,
                        contact, "phd")
    report = DiagnosticReport(1, phone, technician, "E-1", "low", today)
    engineer.sign_off_report(report)
    assert report.findings == ["signed off by engineer (Eugene)"]


def test_manager_approves_within_limit(contact, today, order):
    """A manager approves estimates under the limit."""
    from src.workflow.estimate import Estimate
    manager = Manager(1, "Mary", today.replace(year=2020), 1200.0,
                      contact, "repairs", 200.0)
    cheap = Estimate(1, order, 5.0, 10.0, 1000.0, today)
    expensive = Estimate(2, order, 100.0, 10.0, 1000.0, today)
    assert manager.approve_estimate(cheap)
    assert not manager.approve_estimate(expensive)


def test_manager_team_payroll(contact, today):
    """Team payroll sums the member salaries."""
    manager = Manager(1, "Mary", today.replace(year=2020), 1200.0,
                      contact, "repairs", 200.0)
    member = Employee(2, "Ivan", today.replace(year=2021), 600.0, contact)
    manager.add_to_team(member)
    assert manager.team_payroll() == 600.0
    assert manager.team == [member]


def test_receptionist_check_in(contact, today, phone):
    """The receptionist registers devices and schedules pickups."""
    receptionist = Receptionist(1, "Olga", today.replace(year=2022), 400.0,
                                 contact, ["en", "ru"], 3)
    assert "galaxy s21" in receptionist.check_in_device(phone)
    assert "2026-12-05" in receptionist.schedule_pickup(today)


def test_hr_manager_vacancies_and_trainings(contact, today):
    """HR opens vacancies and books trainings inside the budget."""
    hr = HRManager(1, "Ira", today.replace(year=2021), 700.0, contact, 100.0)
    hr.open_vacancy("technician")
    hr.schedule_training("soldering", 60.0)
    assert hr.vacancies == ["technician"]
    assert hr.training_cost_total() == 60.0
    with pytest.raises(ValueError):
        hr.schedule_training("microelectronics", 60.0)


def test_technician_can_service(technician, phone, laptop):
    """Sam repairs phones but not laptops."""
    assert technician.can_service(phone)
    assert not technician.can_service(laptop)


def test_technician_take_order(technician, order, phone, today):
    """Taking an order links the technician to the order."""
    technician.take_order(order, phone, today)
    assert technician.workload_count() == 1
    assert order.technician is technician


def test_technician_take_order_without_skill(contact, order, laptop, today):
    """A technician cannot take an order outside their skills."""
    from src.staff.qualification import Qualification
    narrow = Qualification("senior", ["phone"], today.replace(year=2027), "ACME")
    technician = Technician(2, "Sam", today.replace(year=2024), 800.0,
                            contact, narrow, "phone")
    with pytest.raises(InsufficientQualificationError):
        technician.take_order(order, laptop, today)


def test_technician_expired_qualification(technician, order, phone, today):
    """An expired certificate blocks taking orders."""
    technician.qualification.valid_until = today.replace(year=2025)
    with pytest.raises(InsufficientQualificationError):
        technician.take_order(order, phone, today)


def test_technician_complete_job(technician, order, phone, today):
    """Finishing a job frees the technician again."""
    technician.take_order(order, phone, today)
    technician.complete_job(order)
    assert technician.workload_count() == 0


def test_qualification_skills_and_renew(qualification, today):
    """Skills are checked by tag and certificates can be renewed."""
    assert qualification.has_skill("phone")
    assert not qualification.has_skill("television")
    assert not qualification.is_expired(today)
    qualification.renew(today.replace(year=2030))
    assert qualification.valid_until.year == 2030


def test_shift_duration_and_conflicts(today):
    """Shifts know their length and their overlaps."""
    morning = Shift(today, 8, 12, "shop")
    afternoon = Shift(today, 11, 15, "shop")
    evening = Shift(today, 18, 22, "shop")
    assert morning.duration_hours() == 4
    assert morning.conflicts_with(afternoon)
    assert not morning.conflicts_with(evening)


def test_schedule_availability(technician, schedule, today):
    """Vacation days make the technician unavailable."""
    assert schedule.is_available(today)
    schedule.request_vacation(today)
    assert not schedule.is_available(today)


def test_schedule_add_conflicting_shift(schedule, today):
    """Overlapping shifts are refused."""
    schedule.add_shift(Shift(today, 8, 12, "shop"))
    with pytest.raises(RepairFirmError):
        schedule.add_shift(Shift(today, 10, 14, "shop"))


def test_schedule_weekly_hours(schedule, today):
    """Weekly hours sum all booked shifts."""
    schedule.add_shift(Shift(today, 8, 12, "shop"))
    schedule.add_shift(Shift(today, 13, 17, "shop"))
    assert schedule.weekly_hours() == 8


def test_work_schedule_requires_employee(technician):
    """The schedule always knows its employee."""
    schedule = WorkSchedule(technician)
    assert schedule.employee is technician
