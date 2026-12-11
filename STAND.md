# Tierfutter-Shop – Stand
Stand: 12.12.2026

## Jetzt
- Shop läuft live **nur bei alwaysdata** (Plan Free, PHP 8, MariaDB). PHP ruft die 25 Stored Procedures aus `database/procedures.sql` auf (`DB_PROCEDURES = true`). Upload-Paket: `online-upload-alwaysdata/` (lokal, nicht in git).
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung und SQL-Editor (nur `CALL sp_…`). Admins: Quang, Aiyana, Dmitri.
- Lokal: MySQL 8 + Workbench für die Datenbank; die Website läuft nur online.
- Die .md-Dateien beschreiben nur den aktuellen Stand (Regel seit 12.12.2026).

## Offene Fragen an mich
- [ ] Wie lautet die Adresse bei alwaysdata (`https://….alwaysdata.net`)? Dann steht sie in README und CLAUDE.md statt `<konto>`.
- [ ] Sind die 3 Admin-Konten bei alwaysdata gesetzt?
- [ ] Der alte lokale Ordner `online-upload/` (InfinityFree-Paket mit Zugangsdaten): nach `archiv/` verschieben oder löschen?

## Offen
### Als Nächstes
- [ ] Bei alwaysdata hochladen (FileZilla, nach `www/`): `index.html`, `admin.html`, `agb.html`, `datenschutz.html`, `.htaccess`, `css/style.css`, `css/admin.css`, `js/admin.js`, `api/admin/sql_editor.php`, `api/shop/order.php`, `includes/config.php`. `www/includes/config.local.php` nicht anfassen.
- [ ] `database/update_ernaehrungsplan.sql` enthält noch MariaDB-only `ALTER … IF [NOT] EXISTS` → MySQL-8-tauglich machen.

### Später / Ideen
- [ ] „Passwort vergessen“ (optional, falls Zeit bleibt).

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 12.12. Doku auf „nur alwaysdata“ umgestellt: InfinityFree, XAMPP und alte Anleitungen aus allen .md-Dateien, Kommentaren und Meldungen entfernt.
- ✅ 12.12. Admin-Team (Quang, Aiyana, Dmitri) in README und `update_admin.sql` dokumentiert, ohne E-Mail-Adressen.
- ✅ 11.12. Projekt-Grundordnung angelegt (STAND, ENTSCHEIDE, verlauf, archiv, AGENTS, docs/projekt-konzept.md, Optik-Prüfer).
- ✅ 11.12. Optik-Prüfer erster Lauf: 3 Fehler repariert (AGB-Titel auf 320 px, Admin „Neue Tabelle“ auf dem Handy, Sprechblase über dem Logo), danach 0 Befunde.
- ✅ 27.11. SQL-Editor im Admin: Klartext-Passwort wird gehasht, Prozedur `sp_rolle_aendern` (PR #14).
- ✅ 27.11. PHP ruft Stored Procedures mit `CALL` auf, Schalter `DB_PROCEDURES` (PR #13).
- ✅ 27.11. API-Dateien nach Thema in Unterordner sortiert (PR #12).
