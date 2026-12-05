"""Counts classes, fields, behaviors and associations in the domain.

Used by CI to prove the lab minimums and by the README to generate
the class inventory tables:

    python tools/inventory.py            # print the summary
    python tools/inventory.py --check    # fail below the minimums
    python tools/inventory.py --tables   # print markdown tables
"""

import ast
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"

MIN_CLASSES = 50
MIN_FIELDS = 150
MIN_BEHAVIORS = 100
MIN_ASSOCIATIONS = 30


class ClassInfo:
    """One parsed domain class."""

    def __init__(self, name, package, filename):
        self.name = name
        self.package = package
        self.filename = filename
        self.parents = []
        self.fields = []
        self.behaviors = []
        self.associations = []


def parse_domain():
    """Walk src and collect every class with fields and behaviors."""
    classes = {}
    for path in sorted(SRC.rglob("*.py")):
        if path.name == "__init__.py" or "exceptions" in path.parts:
            continue
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            package = path.parent.name
            info = ClassInfo(node.name, package, path.name)
            info.parents = [parent.id for parent in node.bases
                            if isinstance(parent, ast.Name)]
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    collect_functions(item, info)
            classes[node.name] = info
    return classes


def collect_functions(item, info):
    """Read one method and record its fields and behaviors."""
    if item.name.startswith("_") and item.name != "__init__":
        return
    if item.name == "__init__":
        for arg in item.args.args:
            if arg.arg != "self" and arg.annotation is not None:
                info.associations.append((arg.arg, ast.unparse(arg.annotation)))
        for stmt in ast.walk(item):
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Attribute) and target.value.id == "self":
                        info.fields.append(target.attr)
            if (isinstance(stmt, ast.AnnAssign)
                    and isinstance(stmt.target, ast.Attribute)
                    and stmt.target.value.id == "self"):
                info.fields.append(stmt.target.attr)
                info.associations.append((stmt.target.attr,
                                          ast.unparse(stmt.annotation)))
    else:
        info.behaviors.append(item.name)


def count_associations(classes):
    """Association is a typed field or constructor holding a domain class."""
    names = set(classes)
    pairs = set()
    for info in classes.values():
        for target, annotation in info.associations:
            clean = annotation.replace("list[", "").replace("dict[", "")
            clean = clean.replace("]", "").replace(" ", "").strip()
            if any(name in clean for name in names):
                pairs.add((info.name, target))
    return len(pairs)


def summary(classes):
    """The four lab numbers."""
    fields = sum(len(info.fields) for info in classes.values())
    behaviors = sum(len(info.behaviors) for info in classes.values())
    associations = count_associations(classes)
    return len(classes), fields, behaviors, associations


def check_minimums(classes):
    """Exit with an error when a lab minimum is missed."""
    class_count, fields, behaviors, associations = summary(classes)
    problems = []
    if class_count < MIN_CLASSES:
        problems.append(f"classes {class_count} < {MIN_CLASSES}")
    if fields < MIN_FIELDS:
        problems.append(f"fields {fields} < {MIN_FIELDS}")
    if behaviors < MIN_BEHAVIORS:
        problems.append(f"behaviors {behaviors} < {MIN_BEHAVIORS}")
    if associations < MIN_ASSOCIATIONS:
        problems.append(f"associations {associations} < {MIN_ASSOCIATIONS}")
    if problems:
        print("INVENTORY FAILED: " + "; ".join(problems))
        sys.exit(1)
    print(f"inventory ok: {class_count} classes, {fields} fields, "
          f"{behaviors} behaviors, {associations} associations")


def print_tables(classes):
    """Markdown tables per package for the README."""
    packages = {}
    for info in classes.values():
        packages.setdefault(info.package, []).append(info)
    for package in sorted(packages):
        print(f"\n### {package}\n")
        print("| class | parents | fields | behaviors |")
        print("|---|---|---|---|")
        for info in sorted(packages[package], key=lambda c: c.name):
            parents = ", ".join(info.parents) if info.parents else "-"
            print(f"| {info.name} | {parents} | {len(info.fields)} | {len(info.behaviors)} |")
        behaviors = sum(len(info.behaviors) for info in packages[package])
        print(f"\ntotal behaviors: {behaviors}")


def main():
    """Run the requested mode."""
    classes = parse_domain()
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--check":
        check_minimums(classes)
    elif mode == "--tables":
        print_tables(classes)
    else:
        class_count, fields, behaviors, associations = summary(classes)
        print(f"classes: {class_count}")
        print(f"fields: {fields}")
        print(f"behaviors: {behaviors}")
        print(f"associations: {associations}")


if __name__ == "__main__":
    main()
