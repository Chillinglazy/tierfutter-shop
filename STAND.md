# Tierfutter-Shop – Stand
Stand: 11.12.2026 15:15

## Jetzt
- Shop läuft live bei InfinityFree: https://tierfutter-shop.great-site.net (Prepared Statements, keine Stored Procedures erlaubt).
- alwaysdata vorbereitet: Schalter `DB_PROCEDURES` in `config.local.php`, PHP ruft dann die 25 Prozeduren aus `database/procedures.sql` auf. Upload-Paket `online-upload-alwaysdata/`.
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung und SQL-Editor (nur `CALL sp_…`). Letzter PR: #14 (gemerged 27.11.2026).
- Lokal: MySQL 8 + Workbench, kein XAMPP mehr. Projekt-Grundordnung (diese Datei, ENTSCHEIDE, verlauf, Optik-Prüfer) seit 11.12.2026.

## Offene Fragen an mich
- [ ] Lokale Änderung in `database/update_admin.sql` (Admin-Namen statt Beispiel-E-Mail) ist nicht committet. Behalten (dann echte E-Mail-Adressen eintragen, nicht ins öffentliche git) oder verwerfen?
- [ ] alwaysdata: Ist die Seite dort schon online und funktioniert alles (Login, Bestellen, SQL-Editor)? Adresse für die Doku?
- [ ] Sind die 3 Admin-Konten (du + 2 Teammitglieder) live gesetzt?

## Offen
### Als Nächstes
- [ ] Optik-Reparaturen online hochladen (nach dem Merge): `index.html`, `admin.html`, `agb.html`, `datenschutz.html`, `.htaccess`, `css/style.css`, `css/admin.css` – bei InfinityFree und alwaysdata. `config.local.php` nicht anfassen.
- [ ] `database/update_ernaehrungsplan.sql` enthält noch MariaDB-only `ALTER … IF [NOT] EXISTS` → MySQL-8-tauglich machen.
- [ ] README-Kopf nennt noch „MySQL / MariaDB (XAMPP)“ → auf aktuelle Umgebung anpassen.

### Später / Ideen
- [ ] „Passwort vergessen“ (optional, falls Zeit bleibt).

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 11.12. Projekt-Grundordnung angelegt (STAND, ENTSCHEIDE, verlauf, archiv, AGENTS, docs/projekt-konzept.md, Optik-Prüfer).
- ✅ 11.12. Optik-Prüfer erster Lauf: 3 Fehler repariert (AGB-Titel auf 320 px, Admin „Neue Tabelle“ auf dem Handy, Sprechblase über dem Logo), danach 0 Befunde.
- ✅ 27.11. SQL-Editor im Admin: Klartext-Passwort wird gehasht, Prozedur `sp_rolle_aendern` (PR #14).
- ✅ 27.11. alwaysdata: PHP ruft Stored Procedures mit `CALL` auf, Schalter `DB_PROCEDURES` (PR #13).
- ✅ 27.11. API-Dateien nach Thema in Unterordner sortiert (PR #12).
- ✅ 20.11. Admin-Link mit `?v=2` gegen alten Cache (PR #11), HTML-Seiten nicht zwischenspeichern (PR #10).
- ✅ 20.11. Symbole im Ernährungsplan repariert (utf8mb4), Admin-Knopf mit eigenem Admin-Login (PR #9).
- ✅ 20.11. `update_admin.sql` MySQL-8-tauglich (PR #8), Admin-Datenbankverwaltung (PR #7).
