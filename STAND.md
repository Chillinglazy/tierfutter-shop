# Tierfutter-Shop – Stand
Stand: 12.12.2026

## Jetzt
- Shop läuft live **nur bei alwaysdata**: https://tierfutter-shop.alwaysdata.net (Plan Free, PHP 8, MariaDB). PHP ruft die 33 Stored Procedures aus `database/procedures.sql` auf (`DB_PROCEDURES = true`). Upload-Paket: `online-upload-alwaysdata/` (lokal, nicht in git).
- Support (neu 12.12.): Menüpunkt „Support“ mit FAQ und Anfrage-Formular (auch Gäste), Header-Knopf „Anfragen“ für Kunden, „✉ Support“ im Admin-Bereich. **Lokal fertig und getestet, online noch nicht eingespielt.**
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung, SQL-Editor (nur `CALL sp_…`) und Support. Admins: Quang, Aiyana, Dmitri.
- Lokale Testwerkzeuge: PHP 8.3 portable in `C:\Users\qhuyn\tools\php83` (Details in CLAUDE.md).
- Lokal: MySQL 8 + Workbench für die Datenbank; die Website läuft nur online.
- Die .md-Dateien beschreiben nur den aktuellen Stand (Regel seit 12.12.2026).

## Offene Fragen an mich
- (keine)

## Offen
### Als Nächstes
- [ ] **Nutzer:** Update bei alwaysdata einspielen nach `online-upload-alwaysdata/update-2026-12-12-support/ANLEITUNG.md` (1. `4_update_support.sql`, 2. `2_procedures-online.sql` in phpMyAdmin, 3. Ordner `www` mit FileZilla). Enthält auch die Optik-Reparaturen vom 11.12. `config.local.php` nicht anfassen.
- [ ] `database/update_ernaehrungsplan.sql` enthält noch MariaDB-only `ALTER … IF [NOT] EXISTS` → MySQL-8-tauglich machen.
- [ ] Admin-Rollen bei alwaysdata setzt der Nutzer selbst im SQL-Editor der Website: `CALL sp_rolle_aendern(<user_id>, 'admin');` (Aiyana und Dmitri müssen sich zuerst im Shop registrieren).


### Später / Ideen
- [ ] „Passwort vergessen“ (optional, falls Zeit bleibt).

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 12.12. Support-Funktion gebaut (3 Tabellen, 8 Prozeduren, `api/support/`, `api/admin/support.php`), getestet in beiden Modi (API, Browser, Handy 320/390 px, Ausfall-Test); Upload-Paket erstellt.
- ✅ 12.12. Adresse https://tierfutter-shop.alwaysdata.net in die Doku; altes InfinityFree-Paket nach `archiv/online-upload-infinityfree/` (nicht in git).
- ✅ 12.12. Doku auf „nur alwaysdata“ umgestellt: InfinityFree, XAMPP und alte Anleitungen aus allen .md-Dateien, Kommentaren und Meldungen entfernt.
- ✅ 12.12. Admin-Team (Quang, Aiyana, Dmitri) in README und `update_admin.sql` dokumentiert, ohne E-Mail-Adressen.
- ✅ 11.12. Projekt-Grundordnung angelegt (STAND, ENTSCHEIDE, verlauf, archiv, AGENTS, docs/projekt-konzept.md, Optik-Prüfer).
- ✅ 11.12. Optik-Prüfer erster Lauf: 3 Fehler repariert (AGB-Titel auf 320 px, Admin „Neue Tabelle“ auf dem Handy, Sprechblase über dem Logo), danach 0 Befunde.
- ✅ 27.11. SQL-Editor im Admin: Klartext-Passwort wird gehasht, Prozedur `sp_rolle_aendern` (PR #14).
- ✅ 27.11. PHP ruft Stored Procedures mit `CALL` auf, Schalter `DB_PROCEDURES` (PR #13).
- ✅ 27.11. API-Dateien nach Thema in Unterordner sortiert (PR #12).
