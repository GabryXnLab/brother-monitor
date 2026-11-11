# Stampa via CUPS e pannello di stampa del browser

Spostato da `CLAUDE.md`, invariato.

**Questo progetto NON abilita la stampa** — fa solo monitoraggio (toner/drum/stato). La stampa vera e propria è compito di CUPS. Su OS moderni (CUPS 2.3+, verificato su Fedora 44) `ipp-usb` espone la stampante anche come endpoint **IPP Everywhere/AirPrint driverless** (`ipp://localhost:60000/ipp/print`, verificabile con `ipptool -tv http://localhost:60000/ipp/print get-printer-attributes.test` o `avahi-browse -art | grep -i brother`): se compare solo "Salva come PDF" nei dialoghi di stampa del browser, quasi sempre la stampante non è ancora registrata come coda CUPS (non basta che `ipp-usb` sia attivo). Si registra con:
```bash
sudo lpadmin -p Brother -E -v "ipp://localhost:60000/ipp/print" -m everywhere
lpoptions -d Brother   # opzionale: default utente
```
Nessun driver Brother proprietario necessario — `-m everywhere` usa il driver IPP Everywhere integrato in CUPS. Il campo `cups_printer` in `printer_monitor/config.py`/`config.yaml` (usato dal pulsante "Stampa pagina di test" in Impostazioni, `printer_monitor/main_window.py:_print_test_page`) deve corrispondere esattamente al nome coda scelto qui (`lpstat -p` per verificare).

**Qualità/DPI non selezionabile dal pannello di stampa "rapido" del browser (Chrome/Vivaldi/Chromium)**: non è un problema di CUPS o di questo progetto — quel pannello ha un set di campi fisso e hardcoded (formato carta, scala, fronte/retro), la qualità driver-specific non c'è mai stata su nessuna distro. Va usato "Stampa con dialogo di sistema" (`Ctrl+Shift+P`), dove `cupsPrintQuality` (Draft/Normal/High) è disponibile. **Non creare code CUPS duplicate per aggirarlo** (tentato e scartato l'2026-08-13: confonde l'elenco stampanti senza risolvere il vero limite). Se serve saltare il pannello rapido di default, esiste la policy Chromium `PrintPreviewDisabled` (non applicata di default, vedi README).
