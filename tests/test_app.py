from printer_monitor.app import _make_driver
from printer_monitor.config import PrinterConfig
from printer_monitor.drivers.snmp import SNMPDriver


def test_make_driver_snmp():
    driver = _make_driver(PrinterConfig(driver="snmp", host="127.0.0.1"))
    assert isinstance(driver, SNMPDriver)
