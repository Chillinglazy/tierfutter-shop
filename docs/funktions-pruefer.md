# Funktions-Prüfer

Agent `.claude/agents/funktions-pruefer.md` benutzt den Shop wie ein Mensch, der auch Fehler macht, findet Sackgassen und fehlende Rückmeldungen, repariert sie und sichert jede Reparatur mit einem Test in `tools/tests/`.

## Starten
Ablauf und Befehl stehen oben in `tools/tests/run.py` und in `CLAUDE.md` („Funktions-Tests“): Test-DB mit `schema.sql` + `procedures.sql`, zwei Testserver (`DB_PROCEDURES` true/false), Admin-Konto der Test-DB über Umgebungsvariablen, dazu `TEST_MAIL_DIR`, `TEST_LEERLAUF_URL`, `TEST_APACHE_URL`, `TEST_PHP`/`TEST_PHP_INI` (sonst werden diese Tests übersprungen). Nur einzelne Tests: `--nur <Teil des Namens>`. Support erlaubt 5 neue Anfragen pro Stunde und IP: nach mehreren Läufen Test-DB neu aufsetzen; neue Tests senden darum keine echten Anfragen, wenn es nicht nötig ist.

Abgelaufene Anmeldung im Browser nachstellen: `seite.context.clear_cookies()` (wirkt für die Seite wie Leerlauf oder ein Passwortwechsel in einem anderen Browser); echter Leerlauf mit der Leerlauf-Kopie (3 Sekunden).

## Was geprüft wird (Testdateien)
- `test_shop.py`: abgelaufene Anmeldung (Warenkorb, Bestellung, Support; mitten in Kasse, Plan speichern und Support-Formular öffnet sich das Anmeldefenster darüber und die Eingaben bleiben), „Anmelden und Plan speichern“ mit Umweg über „Passwort vergessen?“ (und Gegenprobe: abgebrochen = nichts speichern), Höchstmenge, Menge eintippen (Unsinn, 0, über 99), Warenkorb leeren mit Rückfrage, Neu laden nach Ladefehler, Warenkorb ohne Produkte, Doppelklicks (Plan speichern), Bestätigung trotz geschlossenem Dialog, Meldung über offenem Dialog, Plan nach dem Anmelden speichern, mehrere Krankheiten, Kategorie-Kacheln, unmögliche Filterwerte, Rundgang ohne JavaScript-Fehler.
- `test_fenster.py`: Shop in zwei Tabs (Bestellung nur dessen, was angezeigt wird; veralteter Warenkorb nach Bestellung im anderen Tab; Gast-Warenkorb geht zwischen Tabs nicht verloren; Anmeldung im anderen Tab wird übernommen), Wechsel Anmelden/Registrieren behält Eingaben, Registrieren mit vorhandener E-Mail zeigt „Passwort vergessen?“, Antwort in „Meine Support-Anfragen“ mit abgelaufener Anmeldung behält den Text, Konto-Menü schliesst beim Wegtabben, Krankheiten nachladen, Antwort auf gelöschte Support-Anfrage.
- `test_admin.py`: Doppelklick beim Speichern einer Zeile und einer Antwort, Admin-Login ohne Server, Datenbank weg, Antwort auf eine gelöschte Anfrage, abgelaufene Admin-Anmeldung erklärt sich und der SQL-Befehl bleibt stehen.
- `test_passwort.py`: ganzer Ablauf „Passwort vergessen“ (braucht `TEST_MAIL_DIR`), benutzter/falscher Link, Zurück zum Anmelden, Weg zum Support, angemeldet ohne „Zurück zum Anmelden“, andere Sitzungen enden nach dem Passwortwechsel.
- `test_sicherheit.py` / `test_datenschutz.py`: Leerlauf-Abmeldung (Shop, Admin), Wartungs-Vorschau mit Apache, Löschfristen.

## Von Hand geprüft (ohne eigenen Test)
SQL-Editor mit Tippfehlern (fehlende Klammer, falsche Anzahl Werte, Text statt Zahl, zweiter Befehl, SELECT, leer, Menge über 99, falscher Status), fehlende Prozeduren (FAQ, Support, Warenkorb: verständliche Meldung), Konto-Menü mit Pfeiltasten/Escape, Abmelden mit abgelaufener Anmeldung, Wartung ein/aus im Admin mit Vorschau auf Apache (Admin abmelden → Shop zeigt Wartung, wieder anmelden → Vorschau zurück), abgelaufene Passwort-Links werden beim nächsten Besuch gelöscht (beide Modi), Passwort-Fenster mit ungleichen Passwörtern und falschem Link.

## Noch nicht geprüft
- Zurück-Taste des Handys bei offenem Dialog (Seite ist eine Single Page, Zurück verlässt den Shop).
- Produkt wird gelöscht, während ein Gast es im Warenkorb hat (Gastbestellung enthält dann nur die übrigen Produkte).
