"""Classes for clients, their devices and diagnostics."""

from .address import Address
from .client import Client
from .contact_info import ContactInfo
from .device import Device
from .device_component import DeviceComponent
from .diagnostic_report import DiagnosticReport
from .laptop import Laptop
from .phone import Phone
from .refrigerator import Refrigerator
from .repair_request import RepairRequest
from .television import Television
from .washing_machine import WashingMachine

__all__ = [
    "Address", "Client", "ContactInfo", "Device", "DeviceComponent",
    "DiagnosticReport", "Laptop", "Phone", "Refrigerator", "RepairRequest",
    "Television", "WashingMachine",
]
