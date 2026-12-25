# Funktions-Prüfer

Agent `.claude/agents/funktions-pruefer.md` benutzt den Shop wie ein Mensch, der auch Fehler macht, findet Sackgassen und fehlende Rückmeldungen, repariert sie und sichert jede Reparatur mit einem Test in `tools/tests/`.

## Starten
Ablauf und Befehl stehen oben in `tools/tests/run.py` und in `CLAUDE.md` („Funktions-Tests“): Test-DB mit `schema.sql` + `procedures.sql`, zwei Testserver (`DB_PROCEDURES` true/false), Admin-Konto der Test-DB über Umgebungsvariablen. Nur einzelne Tests: `--nur <Teil des Namens>`. Support erlaubt 5 neue Anfragen pro Stunde: nach mehreren Läufen Test-DB neu aufsetzen.

## Was geprüft wird (Testdateien)
- `test_shop.py`: abgelaufene Anmeldung (Warenkorb, Bestellung, Support), Höchstmenge, Menge eintippen (Unsinn, 0, über 99), Warenkorb leeren mit Rückfrage, Neu laden nach Ladefehler, Warenkorb ohne Produkte, Doppelklicks (Plan speichern), Bestätigung trotz geschlossenem Dialog, Meldung über offenem Dialog, Plan nach dem Anmelden speichern, mehrere Krankheiten, Kategorie-Kacheln, unmögliche Filterwerte, Rundgang ohne JavaScript-Fehler.
- `test_fenster.py`: Shop in zwei Tabs (Bestellung nur dessen, was angezeigt wird; veralteter Warenkorb nach Bestellung im anderen Tab; Gast-Warenkorb geht zwischen Tabs nicht verloren; Anmeldung im anderen Tab wird übernommen), Wechsel Anmelden/Registrieren behält Eingaben, Konto-Menü schliesst beim Wegtabben, Krankheiten nachladen, Antwort auf gelöschte Support-Anfrage.
- `test_admin.py`: Doppelklick beim Speichern einer Zeile und einer Antwort, Admin-Login ohne Server, Datenbank weg, Antwort auf eine gelöschte Anfrage.

## Von Hand geprüft (ohne eigenen Test)
SQL-Editor mit Tippfehlern (fehlende Klammer, falsche Anzahl Werte, Text statt Zahl, zweiter Befehl, SELECT), fehlende Prozeduren (FAQ, Support, Warenkorb: verständliche Meldung), Konto-Menü mit Pfeiltasten/Escape, Abmelden mit abgelaufener Anmeldung, Wartung ein/aus im Admin.

## Noch nicht geprüft
- Wartungsmodus und Fehlerseiten mit `.htaccess` (braucht Apache, `php -S` ignoriert `.htaccess`).
- Zurück-Taste des Handys bei offenem Dialog (Seite ist eine Single Page, Zurück verlässt den Shop).
- Produkt wird gelöscht, während ein Gast es im Warenkorb hat (Gastbestellung enthält dann nur die übrigen Produkte).
