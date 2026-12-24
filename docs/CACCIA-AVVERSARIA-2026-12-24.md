<!-- Resoconto della caccia avversaria del 2026-12-24: cosa è cambiato, cosa NON è verificato (nessuna stampante vera), cosa resta aperto. -->
# Caccia avversaria: risposte malformate, scadenze, stati «buoni» falsi

Base: `master` @ 97cfc02 (`origin/main` non esiste). Nessun ramo in corso né handoff nel repo.

## Cosa è cambiato (un commit per difetto, ciascuno con test rosso prima)

1. HTTP: `Average Coverage .%` o `8.2.6%` sollevava `ValueError` da `fetch()`, non gestita.
2. App: `driver: snmp` non si avviava (`from drivers.snmp` → `ModuleNotFoundError`).
3. Livelli ignoti: HTTP li dava 0% (falso allarme), SNMP 100% (max -2) o 0% (livello -2/-3).
   Ora `UNKNOWN_PCT` (-1): «—», nessun avviso né icona gialla. `max = -1` resta 100%.
4. SNMP: `hrPrinterStatus` 1, 2 o fuori elenco era «Pronto». Ora «Errore»; `other(1)` con
   `hrDeviceStatus` running(2) è standby → «Risparmio» (un OID in più, tabella RFC 2790).
5. HTTP: scadenza di 10 s sull'intera risposta (`timeout=5` valeva solo per singola lettura).

## Comandi ed esiti

- `uv sync --dev`, poi `uv run pytest`: subito INTERNALERROR (`libEGL.so.1` assente).
  Installate con apt le librerie Qt elencate in `ci.yml`; nessuna modifica al repo.
- Test prima: **55 verdi, 0 rossi**. Dopo: **73 verdi** su Python 3.13 e su 3.11.
- `uv build`: sdist e wheel costruiti.
- App avviata offscreen per 25 s (HOME temporanea, snmp + http su loopback chiusi):
  resta in piedi fino al timeout, storico registrato `offline` per entrambe.
- Il progetto non ha un linter configurato: clippy non si applica.

## NON verificato

- Nessuna stampante vera. In particolare: che la DCP-L2550DN risponda in SNMP con i codici
  -2/-3, e quali `hrPrinterStatus` usi in standby e in errore.
- Se un firmware in standby riporta `other(1)` senza `hrDeviceStatus` running, ora risulta
  «Errore» (con notifica): scelta prudente, ma da provare sull'hardware.
- Python 3.12; aspetto grafico di «—» (controllato solo il testo).

## Visto e non corretto

- La scadenza non copre le intestazioni HTTP inviate a gocce né la risoluzione DNS (SNMP).
- `fetch()` gira sul thread della GUI: una stampante lenta la congela (fino alla scadenza per
  ciascuna delle due richieste). Spostarlo in un worker è un lavoro a sé.
- La classe CSS di stato diversa da `moniOk`/`moniError`/`moniWarn` dà «offline». Ricordo
  varianti come `moniWarning`, ma senza una pagina reale non l'ho cambiata.
- Pagina info senza contatore pagine: resta 0, anche nello storico.
- `hrPrinterStatus` 5 è «warmup» ma è mostrato come «Risparmio».
- `BrotherTray.update_status` (segnata UNUSED) mostrerebbe `-1%`: nessuno la chiama fuori dai test.
- `CLAUDE.md` dice repo pubblico, l'incarico dice privato: trattato come pubblico.

## Scartato

- `raise_for_status()`: nasconderebbe un errore letto da `status.html` se solo la pagina info
  fallisce; con i livelli ignoti il caso è già coperto.
- `None` per i livelli ignoti: richiede tipi e migrazione dello storico (colonna NOT NULL).
- Thread con scadenza attorno a `fetch()`: lascerebbe thread appesi.
- Forma `tests/it/main.rs`: repo Python, seguita la struttura `tests/` esistente.
