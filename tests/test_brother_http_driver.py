# tests/test_brother_http_driver.py
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import requests
from unittest.mock import patch, MagicMock
from printer_monitor.drivers import brother_http
from printer_monitor.drivers.brother_http import BrotherHTTPDriver, _parse_info, _parse_status
from printer_monitor.drivers.base import PrinterData, UNKNOWN_PCT
from tests.conftest import INFO_HTML_FIXTURE, STATUS_HTML_OK, STATUS_HTML_IDLE, STATUS_HTML_ERROR


def test_parse_info_toner_drum():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert data.toner_pct == 40
    assert data.drum_pct == 88


def test_parse_info_device_info():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert "DCP-L2550DN" in data.model
    assert data.serial == "E78283F1N254602"
    assert data.firmware == "ZF"
    assert data.memory_mb == 128


def test_parse_info_counters():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert data.page_count == 1472
    assert data.avg_coverage == pytest.approx(8.26)


def test_parse_info_jams():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert data.jams["total"] == 2
    assert data.jams["tray1"] == 1
    assert data.jams["inside"] == 1
    assert data.jams["rear"] == 0


def test_parse_info_replace_counts():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert data.replace_counts["toner"] == 1
    assert data.replace_counts["drum"] == 0


def test_parse_info_errors():
    data = _parse_info(INFO_HTML_FIXTURE)
    assert len(data.errors) >= 2
    descs = [e["desc"] for e in data.errors]
    assert any("Incepp" in d for d in descs)


def test_parse_status_sleep():
    data = PrinterData()
    _parse_status(STATUS_HTML_OK, data)
    assert data.status == "sleep"
    assert "Risparmio" in data.status_detail


def test_parse_status_idle():
    data = PrinterData()
    _parse_status(STATUS_HTML_IDLE, data)
    assert data.status == "idle"


def test_parse_status_error():
    data = PrinterData()
    _parse_status(STATUS_HTML_ERROR, data)
    assert data.status == "error"


def _mock_response(text: str) -> MagicMock:
    resp = MagicMock()
    resp.text = text
    return resp


def test_fetch_returns_data_when_online():
    with patch("printer_monitor.drivers.brother_http.requests.get") as mock_get:
        mock_get.side_effect = [
            _mock_response(INFO_HTML_FIXTURE),
            _mock_response(STATUS_HTML_IDLE),
        ]
        driver = BrotherHTTPDriver(base_url="http://fake:9999")
        data = driver.fetch()
    assert data.toner_pct == 40
    assert data.drum_pct == 88
    assert data.status == "idle"


def test_fetch_returns_offline_on_connection_error():
    with patch("printer_monitor.drivers.brother_http.requests.get",
               side_effect=requests.exceptions.ConnectionError):
        driver = BrotherHTTPDriver(base_url="http://fake:9999")
        data = driver.fetch()
    assert data.status == "offline"
    assert data.toner_pct == 0


@pytest.mark.parametrize("value", [".", "8.2.6"])
def test_parse_info_malformed_coverage_does_not_raise(value):
    data = _parse_info(f"<p>Average Coverage {value}% Page Counter 12</p>")
    assert data.avg_coverage == 0.0
    assert data.page_count == 12


def test_parse_info_missing_levels_are_unknown_not_zero():
    data = _parse_info("<html><body>Service Unavailable</body></html>")
    assert data.toner_pct == UNKNOWN_PCT
    assert data.drum_pct == UNKNOWN_PCT


class _DripHandler(BaseHTTPRequestHandler):
    """Risponde un byte ogni 0,1 s: ogni lettura rientra nel timeout, il totale no."""

    def do_GET(self):
        self.send_response(200)
        body = b'<span class="moni moniOk">x</span>'
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            for i in range(len(body)):
                # ermetico: serve tempo reale per simulare la risposta a gocce su loopback
                time.sleep(0.1)
                self.wfile.write(body[i:i + 1])
        except OSError:
            pass  # il client ha chiuso alla scadenza

    def log_message(self, *args):
        pass


def test_fetch_gives_up_on_dripping_response(monkeypatch):
    monkeypatch.setattr(brother_http, "_DEADLINE", 0.5, raising=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), _DripHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        data = BrotherHTTPDriver(f"http://127.0.0.1:{server.server_port}").fetch()
    finally:
        server.shutdown()
        server.server_close()
    assert data.status == "offline"
