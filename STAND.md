# Tierfutter-Shop – Stand
Stand: 25.12.2026

## Jetzt
- Shop läuft live **nur bei alwaysdata**: https://tierfutter-shop.alwaysdata.net (Plan Free, PHP 8, MariaDB). PHP ruft die 35 Stored Procedures aus `database/procedures.sql` auf (`DB_PROCEDURES = true`). Upload-Paket: `online-upload-alwaysdata/` (lokal, nicht in git), geordnet in `1_naechstes-update/`, `2_neuinstallation/`, `3_schon-eingespielt/` (Übersicht `LIESMICH.md`).
- Support: Menüpunkt „Support“ mit FAQ und Anfrage-Formular (auch Gäste), „✉ Support“ im Admin-Bereich. Online seit 25.12.
- Neu 25.12. (lokal fertig und getestet, **online noch nicht eingespielt**): Kopfbereich mit Konto-Menü (Bestellungen, Ernährungspläne, Support-Anfragen, Admin-Bereich, Abmelden), Warenkorb mit Zahl, oranger Punkt + Zahl bei neuer Support-Antwort (Spalte `support_tickets.customer_unread`, 2 neue Prozeduren), Wechsel Anmelden/Registrieren im Dialog, Link „Admin“ unten auf der Seite.
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung, SQL-Editor (nur `CALL sp_…`) und Support. Admins: Quang, Aiyana, Dmitri.
- Lokale Testwerkzeuge: PHP 8.3 portable in `C:\Users\qhuyn\tools\php83` (Details in CLAUDE.md).
- Lokal: MySQL 8 + Workbench für die Datenbank; die Website läuft nur online.
- Die .md-Dateien beschreiben nur den aktuellen Stand (Regel seit 12.12.2026).

## Offene Fragen an mich
- (keine)

## Offen
### Als Nächstes
- [ ] **Nutzer:** Update einspielen nach `online-upload-alwaysdata/1_naechstes-update/2026-12-25-konto-menue-antworten/ANLEITUNG.md` (1. `5_update_support_ungelesen.sql`, 2. `2_procedures-online.sql` in phpMyAdmin, 3. Inhalt von `www` mit FileZilla). Danach Ordner nach `3_schon-eingespielt/`.
- [ ] **Ganze Seite auf Produktions-Niveau** (Wunsch Quang 25.12.): Startbereich, Produktkarten, Filter, Ernährungsplan, Dialoge, Formulare, Support, Fusszeile, Admin-Bereich im Stil des neuen Kopfbereichs; wirkt nicht „nach KI“ (keine Emoji-/Pfeil-Symbole als Schmuck, ruhige Abstände, klare Knöpfe). Muss **wirklich benutzerfreundlich** sein und **SEO** berücksichtigen (Titel/Beschreibung, Überschriften-Reihenfolge, Alt-Texte, strukturierte Daten für Produkte, schnelle Ladezeit, Barrierefreiheit). Als eigenes Update.
- [ ] `database/update_ernaehrungsplan.sql` enthält noch MariaDB-only `ALTER … IF [NOT] EXISTS` → MySQL-8-tauglich machen.
- [ ] Admin-Rollen bei alwaysdata setzt der Nutzer selbst im SQL-Editor der Website: `CALL sp_rolle_aendern(<user_id>, 'admin');` (Aiyana und Dmitri müssen sich zuerst im Shop registrieren).


### Später / Ideen
- [ ] „Passwort vergessen“ (optional, falls Zeit bleibt).

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 25.12. Kopfbereich neu (Konto-Menü, Warenkorb-Zahl, Handy 320/390 px in einer Zeile), Zahl bei neuen Support-Antworten, getestet in beiden Modi + Ausfall-Test; Upload-Paket neu geordnet.
- ✅ 25.12. Support-Update vom 12.12. ist online (Quang).
- ✅ 12.12. Support-Funktion gebaut (3 Tabellen, 8 Prozeduren, `api/support/`, `api/admin/support.php`), getestet in beiden Modi (API, Browser, Handy 320/390 px, Ausfall-Test); Upload-Paket erstellt.
- ✅ 12.12. Adresse https://tierfutter-shop.alwaysdata.net in die Doku; altes InfinityFree-Paket nach `archiv/online-upload-infinityfree/` (nicht in git).
- ✅ 12.12. Doku auf „nur alwaysdata“ umgestellt: InfinityFree, XAMPP und alte Anleitungen aus allen .md-Dateien, Kommentaren und Meldungen entfernt.
- ✅ 12.12. Admin-Team (Quang, Aiyana, Dmitri) in README und `update_admin.sql` dokumentiert, ohne E-Mail-Adressen.
- ✅ 11.12. Projekt-Grundordnung angelegt (STAND, ENTSCHEIDE, verlauf, archiv, AGENTS, docs/projekt-konzept.md, Optik-Prüfer).
- ✅ 11.12. Optik-Prüfer erster Lauf: 3 Fehler repariert (AGB-Titel auf 320 px, Admin „Neue Tabelle“ auf dem Handy, Sprechblase über dem Logo), danach 0 Befunde.
- ✅ 27.11. SQL-Editor im Admin: Klartext-Passwort wird gehasht, Prozedur `sp_rolle_aendern` (PR #14).
- ✅ 27.11. PHP ruft Stored Procedures mit `CALL` auf, Schalter `DB_PROCEDURES` (PR #13).
