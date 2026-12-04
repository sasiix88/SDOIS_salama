"""Classes for the firm's employees."""

from .employee import Employee
from .engineer import Engineer
from .hr_manager import HRManager
from .manager import Manager
from .qualification import Qualification
from .receptionist import Receptionist
from .shift import Shift
from .technician import Technician
from .work_schedule import WorkSchedule

__all__ = [
    "Employee", "Engineer", "HRManager", "Manager", "Qualification",
    "Receptionist", "Shift", "Technician", "WorkSchedule",
]
