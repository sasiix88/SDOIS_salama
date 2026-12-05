# PPOIS Course

Laboratory assignments for the "Design of Intelligent Systems Software" course, by Salama Younis.

Languages: **C++17** (lab1, GoogleTest, CMake) and **Python** (lab2, pytest). Everything works from the console, no IDE required.

## Repository structure

- `lab1/` - OOP fundamentals: two classes with unit tests, coverage, Doxygen docs and a console menu app
- `lab2/` - Repair Firm domain: 53 Python classes over seven packages (clients, staff, parts, workflow, finance, quality, firm), 146 pytest tests with 97% coverage, an interactive console menu, a class inventory checker and a full README with the class tables (`lab2/repair_firm/README.md`)
- `lab3/` - (in progress)
- `lab4/` - (in progress)

## Lab 1 variants

- **1.3 Rectangle** - an axis-aligned rectangle with integer vertex coordinates: coordinate access, moving, resizing, pre/post increment/decrement, bounding union (`+`, `+=`), intersection (`-`, `-=`), equality, stream I/O.
- **1.4.1 Set** - an unordered Cantor set whose elements may be nested sets: emptiness check, add/remove, cardinality, membership (`[]`), union/intersection/difference (`+`, `*`, `-` and their compound forms), power set, construction from a string like `{a, b, {a, b}, {}}`.

## Lab 2 - Repair Firm

A repair firm model in Python: clients bring in devices, technicians repair them
with spare parts from the warehouse, and the firm bills the repairs with
estimates, invoices, discounts and warranties. The console menu is separate from
the domain code. Details, class tables and the exception list live in
[`lab2/repair_firm/README.md`](lab2/repair_firm/README.md).

```bash
cd lab2/repair_firm
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.cli       # interactive console menu
pytest --cov=src        # 146 tests, coverage gate at 90%
```

## Building and running Lab 1 (console only)

Each lab is self-contained:

```bash
cd lab1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Run the console menu applications:

```bash
./build/rectangle/RectangleApp
./build/set/SetApp
```

## Tests and coverage

```bash
cd lab1
cmake -S . -B build -DENABLE_COVERAGE=ON
cmake --build build -j
ctest --test-dir build --output-on-failure
cmake --build build --target coverage     # gcovr, fails below 90% line coverage
cmake --build build --target test_report  # HTML test report
cmake --build build --target docs         # Doxygen documentation
```

## CI/CD

GitHub Actions (`.github/workflows/`) automatically on every push and pull request:

- builds the project and runs the unit tests;
- checks that line coverage is over 90%;
- runs cppcheck static analysis;
- generates the Doxygen documentation and uploads it with the test and coverage reports;
- for lab 2: ruff lint, pytest with the 90% coverage gate, and an inventory check that verifies the minimums (50 classes, 150 fields, 100 behaviors, 30 associations) straight from the source code;
- publishes downloadable Linux release artifacts (lab1 binaries and docs, lab2 sources with run instructions) to the repository's Releases section.
