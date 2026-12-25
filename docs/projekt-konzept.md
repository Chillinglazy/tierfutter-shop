# Projekt-Konzept – Tierfutter-Shop

So ist das Projekt organisiert, damit jede neue Sitzung sofort weiterarbeiten kann.

## Steuer-Dateien
| Datei | Wofür |
|---|---|
| `CLAUDE.md` | Projektregeln (oben, Deutsch) + technische Anleitung (unten). Wird jede Sitzung geladen. |
| `AGENTS.md` | Kopie von CLAUDE.md für andere KI-Werkzeuge |
| `STAND.md` | aktueller Stand + **einzige** Offen-Liste (Fragen, Als Nächstes, Später) |
| `ENTSCHEIDE.md` | geltende Entscheide des Nutzers: Datum · Entscheid · Grund |
| `verlauf.md` | was wann gemacht wurde |
| `README.md` | ausführliche Projektdoku für die Schule (Datenmodell, Ablauf, Sicherheit, Entscheidungen) |
| `archiv/` | Sicherungen und alte Dateien (statt löschen) |
| `docs/` | dieses Konzept, Optik-Prüfer-Anleitung |
| `.claude/agents/optik-pruefer.md` | Agent, der die Optik wie ein Mensch prüft |

## Ordner
- Website (wird hochgeladen): `index.html`, `admin.html`, `agb.html`, `datenschutz.html`, `404.html`, `wartung.html`, `wartung.aus`, `robots.txt`, `sitemap.xml`, `.htaccess`, `css/`, `js/`, `assets/`, `api/`, `includes/`
- Datenbank: `database/` (schema.sql = kompletter Neuaufbau, update_*.sql = Nachrüsten, procedures.sql = Stored Procedures)
- Werkzeuge: `tools/optik/` (Optik-Prüfer, nicht hochladen)
- Nur lokal (gitignored): `Abgabe/`, `online-upload-alwaysdata/`, `includes/config.local.php`

## Ablauf jeder Änderung
1. `STAND.md` und `ENTSCHEIDE.md` lesen; Wunsch sofort in `STAND.md` eintragen.
2. Branch `claude/<thema>` vom aktuellen `main` (Claude-Rechner: `git clone` von `github.com/Chillinglazy/tierfutter-shop`).
3. Ändern. Bei CSS/JS die `?v=N` in den HTML-Dateien erhöhen.
4. Testen: `php -l` für alle PHP-Dateien, Testserver mit Test-DB (siehe `docs/optik-pruefer.md`), mit `DB_PROCEDURES = true` wie online (bei PHP-Änderungen auch `false`, die Notlösung). Bei sichtbaren Änderungen Optik-Prüfer.
5. Doku: README.md, CLAUDE.md, STAND.md (abhaken ✅), verlauf.md. Die .md-Dateien zeigen nur den aktuellen Stand: Veraltetes löschen.
6. Commit, Branch pushen und **selbst auf main mergen und pushen** (seit 12.12.2026; bei roten Tests nicht mergen, sondern melden).
7. Gearbeitet wird direkt im lokalen Ordner `C:\Users\qhuyn\Desktop\Web-App-projects\tierfutter-shop`; Git dort erreicht GitHub direkt (ohne `gh`: Merge mit `git merge --no-ff`, dann `git push origin main`).
8. Wenn online betroffen: Upload-Paket `online-upload-alwaysdata/` erneuern und Schritt-für-Schritt-Anleitung geben (alwaysdata: FileZilla nach `www/`, phpMyAdmin; lokal MySQL Workbench).

## Tabus
- Passwörter, `config.local.php`, Upload-Paket nie in git oder Chat. Auf dem Server `config.local.php` nie überschreiben, kein `www/www`.
- `schema.sql` nie in die echte Datenbank importieren (löscht Benutzer und Bestellungen).
- Keine MariaDB-only-SQL; alles muss auf MySQL 8 laufen.
- Nichts löschen ohne Nachfrage, lieber nach `archiv/`.
