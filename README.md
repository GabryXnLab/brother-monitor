<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
    <img src="docs/readme/banner-light.svg" width="100%" alt="Printer Monitor — Know when toner is low before a print fails">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/GabryXnLab/brother-monitor/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/GabryXnLab/brother-monitor/ci.yml?style=for-the-badge&label=CI&color=4caf50&labelColor=1e242b"></a>
  <a href="https://pypi.org/project/brother-monitor/"><img alt="PyPI" src="https://img.shields.io/pypi/v/brother-monitor?style=for-the-badge&label=PyPI&color=4caf50&labelColor=1e242b"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=1e242b">
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-ff9800?style=for-the-badge&labelColor=1e242b"></a>
  <img alt="uvx ready" src="https://img.shields.io/badge/uvx-ready-4caf50?style=for-the-badge&labelColor=1e242b">
</p>

<h3 align="center">
  Know when toner is low before a print fails.<br>
  A lightweight Linux system tray monitor for USB and network printers.
</h3>

<p align="center">
  <sub><i>The application UI is currently in Italian.</i></sub>
</p>

<p align="center">
  <a href="#try-it-in-30-seconds"><b>Try it</b></a> ·
  <a href="#preview"><b>Preview</b></a> ·
  <a href="#what-you-can-do"><b>Features</b></a> ·
  <a href="#supported-printers"><b>Printers</b></a> ·
  <a href="#faq"><b>FAQ</b></a> ·
  <a href="#for-developers"><b>Developers</b></a>
</p>

---

## Preview

<table align="center">
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/status.png" width="420" alt="Status tab showing live toner and drum gauges">
      <br><sub><b>Live status, toner &amp; drum gauges</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/stats.png" width="420" alt="Statistics tab showing page counter history">
      <br><sub><b>Page counters &amp; printing history</b></sub>
    </td>
  </tr>
</table>

---

## Try it in 30 seconds

No setup needed to take a quick look with [`uv`](https://docs.astral.sh/uv/):

```bash
uvx --from brother-monitor printer-monitor
```

To install it permanently as a user tool (recommended):

```bash
uv tool install brother-monitor   # or: pipx install brother-monitor
printer-monitor
```

To launch it automatically when you log in, tick *Impostazioni → Avvia automaticamente al login* inside the app.

### System-wide install (with auto-start on USB plug-in)

```bash
git clone https://github.com/GabryXnLab/brother-monitor.git
cd brother-monitor
bash install.sh
```

This installs to `/usr/local/lib/printer-monitor`, creates a dedicated virtualenv via `uv sync` (no system Python packages required), and adds `printer-monitor` to your `$PATH`. It also sets up an XDG autostart entry, a systemd user service, and a udev rule that starts the monitor automatically whenever a Brother USB printer is plugged in.

> **Using GNOME?** GNOME does not ship a system tray by default. Install the [AppIndicator and KStatusNotifierItem Support](https://extensions.gnome.org/extension/615/appindicator-support/) extension (`sudo dnf install -y gnome-shell-extension-appindicator && gnome-extensions enable appindicatorsupport@rgcjonas.gmail.com` on Fedora), then log out and back in.

---

## What you can do

- **🟢 Glanceable status in your tray** — A color-coded system tray icon (green, amber, red) tells you at a glance whether your printer is ready, running low, or needs attention.
- **📊 Real-time toner and drum gauges** — Clean circular gauges show remaining toner and drum percentages alongside live page counters, paper jams, and the printer's error log.
- **🔔 Heads-up before you run out** — Configurable desktop notifications alert you when toner or drum drops below your chosen threshold, per printer.
- **🔌 Works over USB, not just Wi-Fi** — Most monitors assume a networked printer. Brother USB printers are read locally through [`ipp-usb`](https://github.com/OpenPrinting/ipp-usb), so keeping the cable works out of the box.
- **🌐 Any network printer via SNMP** — Standard Printer MIB (RFC 3805) support lets you monitor non-Brother office and network printers side by side.
- **📈 Keep track of what you print** — Built-in SQLite storage logs your page counters over time so you can check usage history and trends from the Stats and History tabs.
- **🖨️ Monitor multiple printers at once** — Add as many USB and SNMP printers as you need, each with its own polling interval and notification thresholds.

---

## Supported printers

| Driver | Printers | Status |
| :--- | :--- | :--- |
| `brother_http` (USB via `ipp-usb`, or network Brother) | Brother DCP-L2550DN | Tested |
| `brother_http` | Other Brother laser models with the same web UI (`/general/information.html`) | Likely, untested |
| `snmp` | Any printer exposing the standard Printer MIB (RFC 3805) | Toner, drum, status |

The Brother driver parses the printer's built-in web page, so a model with a slightly different HTML layout might show missing values. If yours does, please open a **[new printer model issue](https://github.com/GabryXnLab/brother-monitor/issues/new?template=new_printer_model.yml)** with the page HTML attached — it becomes a test fixture and we can add support for your model.

---

## FAQ

<details>
<summary><b>Does this replace CUPS?</b></summary>
<br>
No. Printer Monitor only <i>monitors</i> toner, drum, counters, and status — printing itself is still handled by CUPS. If your USB printer does not show up in print dialogs yet, check the CUPS driverless setup note under <a href="#for-developers">For developers</a> below.
</details>

<details>
<summary><b>Does it work with USB printers?</b></summary>
<br>
Yes — that's the main reason it exists. Modern Linux distros run <code>ipp-usb</code> automatically via udev, which exposes your USB Brother printer's built-in web interface on <code>http://localhost:60000</code>. Printer Monitor reads it right from there.
</details>

<details>
<summary><b>Which GNOME extension do I need?</b></summary>
<br>
Because GNOME does not expose a legacy system tray natively, install <a href="https://extensions.gnome.org/extension/615/appindicator-support/">AppIndicator and KStatusNotifierItem Support</a> (<code>appindicatorsupport@rgcjonas.gmail.com</code>), enable it, and log out and back in so the tray icon appears.
</details>

<details>
<summary><b>Where are my stats and config stored?</b></summary>
<br>
Your configuration lives at <code>~/.config/printer-monitor/config.yaml</code> (created automatically on first launch). Page counter history is stored locally in a SQLite database on your machine — nothing leaves your computer.
</details>

<details>
<summary><b>Is it free and private?</b></summary>
<br>
Yes. Printer Monitor is 100% free, open source under the <a href="LICENSE">MIT License</a>, with no telemetry, no accounts, and no cloud services. It only talks to the printers you configure.
</details>

---

## For developers

<details>
<summary><b>Configuration (YAML)</b></summary>
<br>

On first launch, a default config is created at `~/.config/printer-monitor/config.yaml`:

```yaml
printers:
  - name: Brother DCP-L2550DN
    driver: brother_http
    url: http://localhost:60000
    cups_printer: Brother_DCP_L2550DN
    polling_interval_sec: 60
    notifications:
      enabled: true
      toner_threshold: 20   # notify when toner drops below this %
      drum_threshold: 15    # notify when drum drops below this %

  - name: Office Printer
    driver: snmp
    host: 192.168.1.50
    community: public
    polling_interval_sec: 120
    notifications:
      enabled: true
      toner_threshold: 10
      drum_threshold: 10
```

- **Brother HTTP driver** (`brother_http`) — Used for Brother printers connected via USB and exposed through `ipp-usb` (typically `http://localhost:60000`). Scrapes the printer's built-in web interface.
- **SNMP driver** (`snmp`) — Used for network printers that expose consumable data via SNMP. Set `host` to the printer's IP and `community` to the SNMP community string (usually `public`).

</details>

<details>
<summary><b>CUPS driverless setup &amp; browser print quality / DPI note</b></summary>
<br>

If your Brother printer is connected via USB and you only see "Save as PDF" in print dialogs, it was probably never registered as a CUPS queue — `ipp-usb` alone exposes it on `localhost`, it doesn't add it to CUPS. On a modern distro (CUPS 2.3+) you don't need Brother's proprietary driver; register it once with IPP Everywhere (driverless):

```bash
systemctl status ipp-usb        # should be active; started automatically via udev when the printer is plugged in
sudo lpadmin -p Brother -E -v "ipp://localhost:60000/ipp/print" -m everywhere
lpoptions -d Brother            # optional: make it your default
```

If it doesn't appear via mDNS/AirPrint discovery, `lpinfo -v | grep ipp` shows the exact URI `ipp-usb` advertises (the port may differ from `60000` if you have multiple USB printers).

**No print quality / DPI option in the browser's quick print panel:** Chrome/Vivaldi/Chromium-based browsers on Linux have a fixed, hardcoded set of fields in their quick print panel (paper size, pages per sheet, scale, duplex) — print quality, DPI, and media type are **not** among them, on any distro or desktop environment. Those driver-specific options only exist in the full OS print dialog, reachable via *Print using system dialog…* (`Ctrl+Shift+P`). There, `cupsPrintQuality` (Draft/Normal/High, mapped by the driverless queue to 300/600/1200 dpi) is available (`lpoptions -p <queue> -l` lists it).

Chromium-based browsers support an enterprise policy (`PrintPreviewDisabled`) that skips the quick panel entirely and opens the system dialog directly on every `Ctrl+P` — useful if you want driver options without the extra step, at the cost of losing the quick panel. Not applied by default in this repo; see the [Vivaldi forum thread](https://forum.vivaldi.net/topic/41862/restoring-print-using-system-dialog) if you want to set it up yourself.

</details>

<details>
<summary><b>Development setup &amp; tests</b></summary>
<br>

Requirements: Linux with a graphical session (X11 or Wayland via XWayland), Python 3.11+, and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/GabryXnLab/brother-monitor.git
cd brother-monitor
uv sync --dev
uv run printer-monitor
```

Run the test suite headless (no display required via `QT_QPA_PLATFORM=offscreen`):

```bash
uv run pytest
```

</details>

<details>
<summary><b>Project structure</b></summary>
<br>

```text
printer_monitor/
  app.py             — entry point (`printer-monitor`), wires Qt components together
  config.py          — YAML config loader/saver
  history.py         — SQLite history storage
  tray.py            — system tray icon and notifications
  main_window.py     — main 4-tab window (Status / Stats / History / Settings)
  widgets.py         — CircularGauge custom widget
  icons/             — vector and raster icons for app and tray
  drivers/
    base.py          — PrinterDriver ABC and PrinterData dataclass
    brother_http.py  — Brother web interface scraper
    snmp.py          — SNMP polling driver
brother_monitor.py   — compatibility shim for `python brother_monitor.py`
tests/               — pytest test suite
```

</details>

---

## License

Released under the **[MIT License](LICENSE)**. Issues and pull requests are welcome.
