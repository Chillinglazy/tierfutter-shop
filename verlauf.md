# Tierfutter-Shop – Verlauf

## Nachtrag 12.12.2026 – Support-Funktion
Neuer Menüpunkt „Support“: FAQ aus der Tabelle `faq` (8 Beispiel-Fragen), Formular „Anfrage stellen“ (auch Gäste, Spamschutz mit verstecktem Feld und höchstens 5 Anfragen pro Stunde), Header-Knopf „Anfragen“ mit Verlauf und Weiterschreiben, Admin-Ansicht „✉ Support“ (antworten, Status, Zähler offener Anfragen). Neue Tabellen `support_tickets`, `support_messages`, `faq` (`schema.sql` + `update_support.sql`), 8 neue Prozeduren (jetzt 33), Datenschutzerklärung ergänzt. Getestet mit portablem PHP 8.3 und MariaDB 11.4: 25 API-Prüfungen in beiden Modi (gleiche Antworten), Klicktest im Browser, Handy 320/390 px, Ausfall-Test (Tabellen/Prozeduren fehlen → verständliche Meldung), Online-Update auf einer Datenbank im alten Stand. Optik-Fehler gefunden und behoben: Support-Bereich auf dem Handy nebeneinander (CSS-Reihenfolge), Navigation auf 320 px zu breit (jetzt Umbruch).

## Nachtrag 12.12.2026 – nur noch alwaysdata
Die Website läuft nur noch bei alwaysdata. README, CLAUDE.md/AGENTS.md, STAND, ENTSCHEIDE und docs/ zeigen nur noch den aktuellen Stand: XAMPP-Installation, InfinityFree-Anleitung und überholte Entscheide entfernt. Auch Code-Kommentare, die Meldung im SQL-Editor (admin.js v6) und `config.local.example.php` (jetzt alwaysdata-Vorlage mit `DB_PROCEDURES = true`) angepasst. Neue Regel: .md-Dateien enthalten nur den aktuellen Stand.

## Nachtrag 12.12.2026 00:25 – Admin-Team dokumentiert
PR #15 selbst gemerged (neue Regel: Claude merged bei grünen Tests). Die drei Admins (Quang, Aiyana, Dmitri) stehen jetzt in README und `database/update_admin.sql`, mit Platzhaltern statt echter E-Mail-Adressen.

## Nachtrag 11.12.2026 15:15 – Projekt geordnet
Grundordnung nach Skill „projekt-start“ angelegt: `STAND.md` (einzige Offen-Liste), `ENTSCHEIDE.md`, `verlauf.md`, `archiv/`, `AGENTS.md`, `docs/projekt-konzept.md`, Optik-Prüfer-Agent (`.claude/agents/optik-pruefer.md`). Bestehende `CLAUDE.md` oben um deutsche Projektregeln ergänzt, alter Inhalt bleibt darunter. Alte `*.bundle`-Dateien aus dem Ordner nach `archiv/` verschoben. Ziel: jede neue Sitzung weiss sofort, wo das Projekt steht.
Optik-Prüfer gebaut (`tools/optik/pruefer.py`, Anleitung `docs/optik-pruefer.md`) und auf Testserver + Test-DB laufen lassen: 6 Grössen, Gast/Kunde/Admin, 174 Fotos. 3 echte Fehler repariert (siehe docs/optik-pruefer.md), danach 0 Befunde. `.htaccess` sperrt zusätzlich `docs/`, `archiv/`, `tools/`.

## Rückblick bis 27.11.2026
- 23.10.: Start: Landingpage mit Produktfilter, Registrierung, Login, Warenkorb (Gast + Datenbank), Bestellung, AGB/Datenschutz.
- 26.10.: Erste Abgabe (Bericht + Präsentation in `Abgabe/`), Projekt vorläufig fertig.
- 30.10.: Projektordner nach `Web-App-projects\tierfutter-shop` umgezogen.
- 06.11.: Ernährungsplan (7 Kategorien, Mehrfachauswahl, „Meine Pläne“, 14 Diät-Produkte), PR #1; zweite Abgabe.
- 13.11.: Live bei InfinityFree (PR #5/#6), Bericht mit Kapitel „Online-Bereitstellung“.
- 20.11.: Admin-Datenbankverwaltung (PR #7–#11), MySQL-8-Tauglichkeit, utf8mb4-Reparatur, kein XAMPP mehr.
- 27.11.: API-Unterordner (PR #12), Stored Procedures + alwaysdata-Schalter (PR #13), SQL-Editor im Admin (PR #14).
