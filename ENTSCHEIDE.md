# Tierfutter-Shop – Entscheide
Format: Datum · Entscheid · Grund. Vor jeder Änderung nachsehen, nichts zurückdrehen ohne mich.
Technische Entscheide zum Shop selbst (Warenkorb, Löschregeln, Zahlung …) stehen ausführlich in `README.md` → „Entscheidungen im Projektverlauf“.

| Datum | Entscheid | Grund |
|---|---|---|
| 23.10.2026 | Reines HTML/CSS/JS + PHP 8 mit PDO, eine Seite `index.html` + JSON-API | Schulprojekt, ohne Framework und Build verständlich |
| 23.10.2026 | `README.md` ist die eine grosse Projektdoku, auf Deutsch (Schweizer „ss“) | Abgabe an die Lehrperson, alles an einem Ort |
| 23.10.2026 | Zugangsdaten nur in `includes/config.local.php`, nie in git | Passwörter gehören nicht ins Repository |
| 06.11.2026 | Ernährungsplan in der Datenbank (`conditions`, `plan_steps`, `product_conditions`), 14 Diät-Produkte | Pläne ohne Code-Änderung pflegbar |
| 06.11.2026 | Claude arbeitet auf Branches + Pull Requests, ich merge selbst auf main | Kontrolle über main; lokale Sicherheitsregel blockiert Merges durch Claude |
| 12.12.2026 | Claude merged/pusht ab jetzt selbst auf main, wenn alle Tests grün sind (ersetzt den Entscheid vom 06.11.) | schneller fertig, ich muss nicht jeden PR selbst mergen |
| 06.11.2026 | Änderungen direkt im lokalen Ordner `C:\Users\qhuyn\Desktop\Web-App-projects\tierfutter-shop` | dort arbeite ich, kein Hin- und Herkopieren |
| 13.11.2026 | Hosting kostenlos bei InfinityFree | kein Budget, PHP + MySQL wie lokal |
| 20.11.2026 | Kein XAMPP mehr: lokal nur MySQL 8 + Workbench, Website nur online | eigene Arbeitsumgebung; Anleitungen für Workbench/InfinityFree |
| 20.11.2026 | Admin-Bereich mit festen Aktionen statt freiem SQL-Feld, 3 Admins (ich + 2 Teammitglieder) | freies SQL könnte den Shop mit einem Tippfehler löschen |
| 27.11.2026 | Stored Procedures in `database/procedures.sql`; PHP nutzt sie nur mit Schalter `DB_PROCEDURES` (alwaysdata), sonst Prepared Statements | InfinityFree erlaubt keine Prozeduren; derselbe Code läuft bei beiden Anbietern |
| 27.11.2026 | SQL-Editor im Admin nur für `CALL sp_…`, Server baut den Aufruf mit Platzhaltern neu | Prozeduren vorführen, ohne freies SQL |
| 11.12.2026 | Projekt-Ordnung (STAND/ENTSCHEIDE/verlauf/archiv) nach Skill „projekt-start“; bestehende CLAUDE.md ergänzt statt ersetzt | effizient weiterarbeiten nach neuer Sitzung |
