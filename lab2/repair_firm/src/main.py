"""Small demo run of the repair firm domain.

The full console menu arrives with the lab2-cli branch; this file just
wires a few objects together so the classes can be tried out:

    python -m src.main
"""

from datetime import date

from .clients.address import Address
from .clients.client import Client
from .clients.contact_info import ContactInfo
from .clients.phone import Phone
from .clients.repair_request import RepairRequest
from .exceptions import TechnicianNotAvailableError
from .finance.loyalty_program import LoyaltyProgram
from .firm.repair_catalog import RepairCatalog
from .firm.repair_firm import RepairFirm
from .staff.qualification import Qualification
from .staff.technician import Technician
from .staff.work_schedule import WorkSchedule
from .workflow.price_list import PriceList
from .workflow.repair_stage import RepairStage


def main() -> None:
    today = date(2026, 12, 4)

    prices = PriceList(today, {"phone": 20.0}, {"diagnostics": 10.0})
    catalog = RepairCatalog(prices)
    catalog.supported_types.append("phone")
    firm = RepairFirm("QuickFix", catalog)

    contact = ContactInfo("+1234567", "alex@example.com", "email")
    address = Address("Minsk", "Main St", "1", "2", "220000")
    loyalty = LoyaltyProgram("bronze", 0, 0.05)
    client = Client(1, "Alex", contact, address, today, loyalty)
    firm.register_client(client)

    phone = Phone(1, "Samsung", "Galaxy S21", "SN-1",
                  date(2024, 1, 1), date(2025, 1, 1), 6.2, "Android", False)
    request = RepairRequest(1, client, phone, "screen cracked", "normal", today)
    client.submit_request(request)
    request.approve()

    order = firm.open_order(1, request, today)
    order.stages = [RepairStage("diagnosis"), RepairStage("repair"), RepairStage("testing")]

    qualification = Qualification("senior", ["phone"], date(2027, 1, 1), "ACME")
    technician = Technician(1, "Sam", date(2024, 5, 1), 800.0, contact, qualification, "phone")
    schedule = WorkSchedule(technician)
    try:
        firm.assign_best_technician(order, [technician], {technician: schedule}, today)
    except TechnicianNotAvailableError as error:
        print(error)

    order.advance_stage(today)
    order.advance_stage(today)
    order.advance_stage(today)
    order.advance_stage(today)

    firm.close_order(1, today)
    print(firm.monthly_summary())


if __name__ == "__main__":
    main()
