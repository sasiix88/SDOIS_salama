# Lab 2 - Repair Firm (Python)

Object-oriented model of a repair firm ("Фирма по ремонту"): clients bring in
devices, technicians repair them with spare parts from the warehouse, and the
firm bills the repairs with estimates, invoices, discounts and warranties.

Language: **Python 3** (stdlib only). Tests: **pytest**. Lint: **ruff**.
The console menu is separate from the domain: the `src/` packages contain no
input or print logic, `src/cli.py` only calls the domain classes.

## How to run

From this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install -r requirements.txt

python -m src.main              # wiring demo
python -m src.cli               # interactive console menu
pytest --cov=src                # tests with coverage (gate: 90%)
ruff check src tests            # lint
python tools/inventory.py       # class/field/behavior/association counts
```

## Summary numbers

| metric | count | requirement |
|---|---|---|
| domain classes | 53 | >= 50 |
| fields | 246 | >= 150 |
| behaviors | 160 | >= 100 |
| associations (without inheritance) | 66 | >= 30 |
| custom exceptions | 12 | 12 |
| tests | 146 | - |
| coverage | 97% | > 90% |

The numbers are produced by `tools/inventory.py`, which parses the source with
`ast`; CI reruns it on every push, so the table can never drift from the code.

## Class inventory

### clients

| class | parents | fields | behaviors |
|---|---|---|---|
| Address | - | 5 | 3 |
| Client | - | 7 | 4 |
| ContactInfo | - | 4 | 3 |
| Device | - | 6 | 3 |
| DeviceComponent | - | 5 | 2 |
| DiagnosticReport | - | 8 | 3 |
| Laptop | Device | 3 | 2 |
| Phone | Device | 3 | 2 |
| Refrigerator | Device | 3 | 2 |
| RepairRequest | - | 7 | 3 |
| Television | Device | 3 | 2 |
| WashingMachine | Device | 3 | 2 |

total behaviors: 31

### staff

| class | parents | fields | behaviors |
|---|---|---|---|
| Employee | - | 5 | 3 |
| Engineer | Employee | 3 | 2 |
| HRManager | Employee | 3 | 3 |
| Manager | Employee | 3 | 3 |
| Qualification | - | 4 | 3 |
| Receptionist | Employee | 2 | 2 |
| Shift | - | 4 | 2 |
| Technician | Employee | 3 | 4 |
| WorkSchedule | - | 3 | 4 |

total behaviors: 26

### parts

| class | parents | fields | behaviors |
|---|---|---|---|
| InventoryAuditor | - | 4 | 3 |
| PartCategory | - | 4 | 2 |
| PurchaseOrder | - | 6 | 4 |
| Shipment | - | 5 | 2 |
| SparePart | - | 5 | 2 |
| StockItem | - | 5 | 5 |
| Supplier | - | 6 | 3 |
| Warehouse | - | 4 | 4 |

total behaviors: 25

### workflow

| class | parents | fields | behaviors |
|---|---|---|---|
| Estimate | - | 8 | 4 |
| JobRecord | - | 7 | 2 |
| PriceList | - | 3 | 3 |
| RepairOrder | - | 8 | 5 |
| RepairStage | - | 5 | 3 |

total behaviors: 17

### finance

| class | parents | fields | behaviors |
|---|---|---|---|
| Bookkeeping | - | 3 | 5 |
| Discount | - | 4 | 2 |
| Invoice | - | 7 | 4 |
| LoyaltyProgram | - | 3 | 3 |
| Payment | - | 5 | 2 |
| Refund | - | 5 | 2 |
| WarrantyClaim | - | 7 | 4 |
| WarrantyPolicy | - | 6 | 3 |

total behaviors: 25

### quality

| class | parents | fields | behaviors |
|---|---|---|---|
| Complaint | - | 7 | 4 |
| NotificationService | - | 2 | 3 |
| NotificationTemplate | - | 4 | 2 |
| Review | - | 5 | 2 |
| ServiceQualityMonitor | - | 3 | 4 |
| TechnicianScorecard | - | 4 | 3 |

total behaviors: 18

### firm

| class | parents | fields | behaviors |
|---|---|---|---|
| BranchOffice | - | 5 | 3 |
| FleetVehicle | - | 5 | 3 |
| OnSiteVisit | - | 6 | 4 |
| RepairCatalog | - | 3 | 3 |
| RepairFirm | - | 5 | 5 |

total behaviors: 18

## Custom exceptions

All derive from one base class, `RepairFirmError`:

| exception | raised when |
|---|---|
| RepairFirmError | base class for every domain error |
| InvalidClientDataError | a client has no name |
| DeviceNotSupportedError | the firm does not repair the device type |
| TechnicianNotAvailableError | no qualified technician is free |
| InsufficientQualificationError | the technician lacks the skill or the certificate |
| PartOutOfStockError | more parts reserved than available |
| InvalidPartError | a part does not fit the device or the supplier catalog |
| OrderNotFoundError | no order with the given id |
| InvalidOrderStateError | an order, stage or visit is in the wrong state |
| EstimateExceededError | an invoice line goes over the approved estimate |
| WarrantyExpiredError | the warranty period or claim count is over |
| PaymentError | a wrong amount, double payment or unapproved refund |

## Domain flow

1. a `Client` with a `ContactInfo`, `Address` and `LoyaltyProgram` registers
2. the client submits a `RepairRequest` with a `Device` (phone, laptop, tv...)
3. the `RepairFirm` opens a `RepairOrder` with `RepairStage` steps
4. a `Technician` takes the order when `Qualification` and `WorkSchedule` allow
5. an `Estimate` prices the labor plus `SparePart`s from the `Warehouse`
6. an `Invoice` bills the total, a `Payment` pays it, `Bookkeeping` records it
7. a `WarrantyClaim` covers re-repairs, a `Review` or `Complaint` rates the job
