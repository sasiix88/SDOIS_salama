"""Tests for the console menu and the demo script."""

import src.cli as cli
import src.main as demo


def run_menu(monkeypatch, answers):
    """Run the menu with scripted input and return printed lines."""
    answer_stream = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answer_stream))
    lines = []
    monkeypatch.setattr("builtins.print",
                        lambda *args, **kwargs: lines.append(" ".join(str(a) for a in args)))
    cli.main()
    return lines


def join(lines):
    """All printed lines as one text."""
    return "\n".join(lines)


def test_menu_rejects_unknown_option(monkeypatch):
    """Unknown menu choices are answered politely."""
    lines = run_menu(monkeypatch, ["99", "0"])
    assert "unknown option" in join(lines)


def test_menu_exits(monkeypatch):
    """Zero leaves the menu."""
    lines = run_menu(monkeypatch, ["0"])
    assert "bye!" in join(lines)


def test_menu_register_client(monkeypatch):
    """A client can be registered through the menu."""
    answers = ["1", "Alex", "+1234567", "alex@example.com",
               "Minsk", "Main St", "1", "11", "0"]
    lines = run_menu(monkeypatch, answers)
    text = join(lines)
    assert "client 1 (Alex) registered" in text
    assert "QuickFix: 1 clients" in text


def test_menu_full_repair_flow(monkeypatch):
    """The whole repair path works through the menu."""
    answers = [
        "1", "Alex", "+1234567", "alex@example.com", "Minsk", "Main St", "1",
        "2", "1", "phone", "samsung", "galaxy s21", "SN-1", "screen", "normal",
        "3", "1",
        "4", "1",
        "5", "1", "5", "1", "5", "1", "5", "1",
        "6", "1", "1", "1000", "1",
        "7", "1",
        "11",
        "0",
    ]
    lines = run_menu(monkeypatch, answers)
    text = join(lines)
    assert "request 1 approved for the galaxy s21" in text
    assert "order 1 opened with 3 stages" in text
    assert "Sam took order 1" in text
    assert "all stages done" in text
    assert "added phone screen" in text
    assert "paid in full" in text
    assert "QuickFix: 1 clients, 1 orders, 1 finished" in text


def test_menu_warranty_before_finish_fails(monkeypatch):
    """A warranty claim on an unfinished order prints a failure."""
    answers = [
        "1", "Alex", "+1234567", "alex@example.com", "Minsk", "Main St", "1",
        "2", "1", "phone", "samsung", "galaxy s21", "SN-1", "screen", "normal",
        "3", "1",
        "8", "1",
        "0",
    ]
    lines = run_menu(monkeypatch, answers)
    assert "failed: only finished orders can be claimed" in join(lines)


def test_menu_complaint_without_clients_fails(monkeypatch):
    """Complaining with no clients prints a failure."""
    lines = run_menu(monkeypatch, ["10", "0"])
    assert "failed: no clients yet, register one first" in join(lines)


def test_menu_bad_number_keeps_asking(monkeypatch):
    """Non numbers make the menu ask again."""
    answers = ["1", "Alex", "+1234567", "alex@example.com",
               "Minsk", "Main St", "1",
               "2", "abc", "1", "phone", "samsung", "galaxy s21",
               "SN-1", "broken", "normal", "0"]
    lines = run_menu(monkeypatch, answers)
    assert "please type a number" in join(lines)


def test_main_demo_runs(capsys):
    """The wiring demo still works."""
    demo.main()
    output = capsys.readouterr().out
    assert "QuickFix: 1 clients, 1 orders, 1 finished" in output
