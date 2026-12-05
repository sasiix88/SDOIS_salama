"""Console menu for running the repair firm by hand.

Run from the repair_firm folder:

    python -m src.cli
"""

from datetime import date

from .clients.address import Address
from .clients.client import Client
from .clients.contact_info import ContactInfo
from .clients.device import Device
from .clients.laptop import Laptop
from .clients.phone import Phone
from .clients.repair_request import RepairRequest
from .exceptions import RepairFirmError
from .finance.discount import Discount
from .finance.invoice import Invoice
from .finance.loyalty_program import LoyaltyProgram
from .finance.payment import Payment
from .finance.warranty_claim import WarrantyClaim
from .finance.warranty_policy import WarrantyPolicy
from .firm.repair_catalog import RepairCatalog
from .firm.repair_firm import RepairFirm
from .parts.part_category import PartCategory
from .parts.spare_part import SparePart
from .parts.stock_item import StockItem
from .parts.warehouse import Warehouse
from .quality.complaint import Complaint
from .quality.review import Review
from .staff.qualification import Qualification
from .staff.technician import Technician
from .staff.work_schedule import WorkSchedule
from .workflow.estimate import Estimate
from .workflow.price_list import PriceList
from .workflow.repair_stage import RepairStage

TODAY = date(2026, 12, 5)
MENU = """
=== QuickFix Repair Firm ===
1. register a client
2. check in a device
3. open a repair order
4. assign a technician
5. advance order to next stage
6. build an estimate
7. issue invoice and take payment
8. file a warranty claim
9. leave a review
10. file a complaint
11. firm summary
0. exit
"""


def ask(text: str) -> str:
    """Print a prompt and return what the user typed."""
    return input(text).strip()


def ask_int(text: str) -> int:
    """Ask until the user types a whole number."""
    while True:
        try:
            return int(ask(text))
        except ValueError:
            print("please type a number")


def ask_choice(text: str, options: list[str]) -> str:
    """Ask until the user picks one of the given options."""
    while True:
        answer = ask(text)
        if answer in options:
            return answer
        print(f"please type one of: {', '.join(options)}")


def make_firm() -> RepairFirm:
    """Create the firm with a technician, stock and a discount ready."""
    prices = PriceList(TODAY, {"phone": 20.0, "laptop": 35.0}, {"diagnostics": 10.0})
    catalog = RepairCatalog(prices)
    catalog.supported_types.extend(["phone", "laptop"])
    firm = RepairFirm("QuickFix", catalog)

    contact = ContactInfo("+1234567", "sam@quickfix.example", "email")
    qualification = Qualification("senior", ["phone", "laptop"], date(2027, 1, 1), "ACME")
    technician = Technician(1, "Sam", date(2024, 5, 1), 800.0, contact, qualification, "phone")
    schedule = WorkSchedule(technician)

    laptop_contact = ContactInfo("+7654321", "max@quickfix.example", "email")
    laptop_qualification = Qualification("senior", ["laptop"], date(2027, 1, 1), "ACME")
    laptop_technician = Technician(2, "Max", date(2024, 6, 1), 800.0,
                                   laptop_contact, laptop_qualification, "laptop")
    laptop_schedule = WorkSchedule(laptop_technician)

    firm.technicians = [technician, laptop_technician]
    firm.schedules = {technician: schedule, laptop_technician: laptop_schedule}

    warehouse = Warehouse(1, Address("Minsk", "Parts St", "9", "1", "220000"), 100)
    category = PartCategory("parts", "phone and laptop spare parts", False)
    part_specs = [
        (1, "phone screen", 60.0, ["galaxy s21", "iphone 15", "redmi note 13"]),
        (2, "phone battery", 30.0, ["galaxy s21", "iphone 15", "redmi note 13"]),
        (3, "phone charging port", 15.0, ["galaxy s21", "iphone 15", "redmi note 13"]),
        (4, "laptop keyboard", 40.0, ["thinkpad t14", "asus vivobook", "hp pavilion"]),
        (5, "laptop screen", 90.0, ["thinkpad t14", "asus vivobook", "hp pavilion"]),
        (6, "laptop battery", 50.0, ["thinkpad t14", "asus vivobook", "hp pavilion"]),
    ]
    for part_id, name, price, models in part_specs:
        part = SparePart(part_id, name, category, price, models)
        warehouse.add_stock(StockItem(part, 5, 2, f"A{part_id}"))
    firm.warehouse = warehouse

    firm.discount = Discount("WELCOME10", 10.0, date(2027, 1, 1), 50.0)
    firm.policy = WarrantyPolicy(1, 6, True, True, 2)
    return firm


def register_client(state: dict) -> None:
    """Ask for client details and add the client to the firm."""
    client_id = len(state["firm"].clients) + 1
    name = ask("full name: ")
    phone = ask("phone number: ")
    email = ask("email: ")
    contact = ContactInfo(phone, email, "email")
    city = ask("city: ")
    street = ask("street: ")
    address = Address(city, street, ask("house number: "), "1", "220000")
    loyalty = LoyaltyProgram("bronze", 0, 0.05)
    client = Client(client_id, name, contact, address, TODAY, loyalty)
    state["firm"].register_client(client)
    print(f"client {client_id} ({name}) registered")


def pick_client(state: dict) -> Client:
    """Return the client the user picks."""
    if not state["firm"].clients:
        raise RepairFirmError("no clients yet, register one first")
    for client in state["firm"].clients:
        print(f"  {client.client_id}. {client.full_name}")
    return state["firm"].clients[ask_int("client id: ") - 1]


def check_in_device(state: dict) -> None:
    """Create a repair request for a device a client brings in."""
    client = pick_client(state)
    kind = ask_choice("device type (phone/laptop): ", ["phone", "laptop"])
    models = (["galaxy s21", "iphone 15", "redmi note 13"] if kind == "phone"
              else ["thinkpad t14", "asus vivobook", "hp pavilion"])
    print(f"supported models: {', '.join(models)}")
    device_id = len(state["devices"]) + 1
    brand = ask("brand: ")
    model = ask("model: ").lower()
    serial = ask("serial number: ")
    description = ask("what is broken: ")
    urgency = ask_choice("urgency (normal/urgent): ", ["normal", "urgent"])
    if kind == "phone":
        device: Device = Phone(device_id, brand, model, serial,
                              date(2024, 1, 1), date(2025, 1, 1), 6.2, "Android", False)
    else:
        device = Laptop(device_id, brand, model, serial,
                        date(2024, 1, 1), date(2025, 1, 1), "i5", 16, "SSD")
    state["devices"].append(device)
    request_id = len(state["requests"]) + 1
    request = RepairRequest(request_id, client, device, description, urgency, TODAY)
    client.submit_request(request)
    request.approve()
    state["requests"].append(request)
    print(f"request {request_id} approved for the {model}")


def pick_request(state: dict) -> RepairRequest:
    """Return an approved request the user picks."""
    approved = [r for r in state["requests"] if r.status == "approved"]
    if not approved:
        raise RepairFirmError("no approved requests, check in a device first")
    for request in approved:
        print(f"  {request.request_id}. {request.device.model}: {request.description}")
    return approved[ask_int("request id: ") - 1]


def open_order(state: dict) -> None:
    """Turn an approved request into a repair order."""
    request = pick_request(state)
    order_id = len(state["firm"].orders) + 1
    order = state["firm"].open_order(order_id, request, TODAY)
    order.stages = [RepairStage("diagnosis"), RepairStage("repair"), RepairStage("testing")]
    state["requests"].remove(request)
    print(f"order {order_id} opened with 3 stages")


def pick_order(state: dict) -> object:
    """Return an order the user picks."""
    if not state["firm"].orders:
        raise RepairFirmError("no orders yet, open one first")
    for order in state["firm"].orders:
        stage = order.current_stage()
        stage_name = stage.name if stage is not None else "-"
        print(f"  {order.order_id}. {order.request.device.model} [{order.status}] now: {stage_name}")
    return state["firm"].orders[ask_int("order id: ") - 1]


def assign_technician(state: dict) -> None:
    """Give an order to a free qualified technician."""
    order = pick_order(state)
    technician = state["firm"].assign_best_technician(
        order, state["firm"].technicians, state["firm"].schedules, TODAY)
    print(f"{technician.full_name} took order {order.order_id}")


def advance_order(state: dict) -> None:
    """Move an order one stage forward."""
    order = pick_order(state)
    order.advance_stage(TODAY)
    stage = order.current_stage()
    if stage is not None:
        print(f"order {order.order_id}: now on '{stage.name}'")
    else:
        print(f"order {order.order_id}: all stages done")


def build_estimate(state: dict) -> None:
    """Price the labor, add a part from stock and show the total."""
    order = pick_order(state)
    hours = float(ask_int("labor hours: "))
    rate = 20.0
    budget = float(ask_int("client budget: "))
    estimate_id = len(state["estimates"]) + 1
    estimate = Estimate(estimate_id, order, hours, rate, budget, TODAY)
    warehouse = state["firm"].warehouse
    for item in warehouse.stock:
        models = ", ".join(item.part.compatible_models)
        print(f"  {item.part.part_id}. {item.part.name} ({item.available()} left, fits: {models})")
    part_id = ask_int("part id to add (0 to skip): ")
    if part_id:
        for item in warehouse.stock:
            if item.part.part_id == part_id:
                estimate.add_part(item)
                print(f"added {item.part.name}")
                break
    estimate.apply_discount(state["firm"].discount)
    order.estimate = estimate
    state["estimates"].append(estimate)
    total = estimate.compute_total()
    print(f"estimate {estimate_id}: {total}")
    if estimate.exceeds_budget():
        print("warning: this is over the client budget")


def issue_invoice(state: dict) -> None:
    """Bill a finished order and take the exact payment."""
    order = pick_order(state)
    if order.estimate is None:
        raise RepairFirmError("build an estimate first")
    invoice_id = len(state["invoices"]) + 1
    invoice = Invoice(invoice_id, order, TODAY, date(2026, 12, 20))
    invoice.add_item("repair work", order.estimate.compute_total())
    payment = Payment(invoice_id, invoice, invoice.compute_total(), "card", TODAY)
    payment.process()
    state["invoices"].append(invoice)
    print(f"invoice {invoice_id}: {invoice.compute_total()} paid in full")


def file_warranty_claim(state: dict) -> None:
    """Ask for a free re-repair under the firm warranty."""
    order = pick_order(state)
    if not order.is_finished():
        raise RepairFirmError("only finished orders can be claimed")
    description = ask("what failed again: ")
    claim_id = len(state["claims"]) + 1
    claim = WarrantyClaim(claim_id, order.request.device, state["firm"].policy,
                          order.closed_at, TODAY, description)
    claim.file()
    state["claims"].append(claim)
    print(f"claim {claim_id} filed and open")


def leave_review(state: dict) -> None:
    """Rate a finished repair."""
    order = pick_order(state)
    rating = ask_int(f"rating (1-5): ")
    comment = ask("comment: ")
    review_id = len(state["reviews"]) + 1
    review = Review(review_id, order, rating, comment, TODAY)
    state["reviews"].append(review)
    print("thanks for the review!" if review.is_positive() else "we will do better")


def file_complaint(state: dict) -> None:
    """Register a complaint about an order."""
    client = pick_client(state)
    order = pick_order(state)
    text = ask("what went wrong: ")
    complaint_id = len(state["complaints"]) + 1
    complaint = Complaint(complaint_id, client, order, text)
    complaint.open(TODAY)
    state["complaints"].append(complaint)
    print(f"complaint {complaint_id} opened, we will look into it")


def show_summary(state: dict) -> None:
    """Print the short firm report."""
    print(state["firm"].monthly_summary())


ACTIONS = {
    "1": register_client,
    "2": check_in_device,
    "3": open_order,
    "4": assign_technician,
    "5": advance_order,
    "6": build_estimate,
    "7": issue_invoice,
    "8": file_warranty_claim,
    "9": leave_review,
    "10": file_complaint,
    "11": show_summary,
}


def main() -> None:
    """Show the menu and run the chosen action until the user exits."""
    state = {
        "firm": make_firm(),
        "devices": [],
        "requests": [],
        "estimates": [],
        "invoices": [],
        "claims": [],
        "reviews": [],
        "complaints": [],
    }
    while True:
        print(MENU)
        choice = ask("choose: ")
        if choice == "0":
            print("bye!")
            break
        action = ACTIONS.get(choice)
        if action is None:
            print("unknown option")
            continue
        try:
            action(state)
        except RepairFirmError as error:
            print(f"failed: {error}")


if __name__ == "__main__":
    main()
