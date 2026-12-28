# Tierfutter-Shop – Entscheide
Format: Datum · Entscheid · Grund. Nur geltende Entscheide; überholte werden ersetzt. Vor jeder Änderung nachsehen, nichts zurückdrehen ohne mich.
Technische Entscheide zum Shop selbst (Warenkorb, Löschregeln, Zahlung …) stehen ausführlich in `README.md` → „Entscheidungen im Projektverlauf“.

| Datum | Entscheid | Grund |
|---|---|---|
| 23.10.2026 | Reines HTML/CSS/JS + PHP 8 mit PDO, eine Seite `index.html` + JSON-API | Schulprojekt, ohne Framework und Build verständlich |
| 23.10.2026 | `README.md` ist die eine grosse Projektdoku, auf Deutsch (Schweizer „ss“) | Abgabe an die Lehrperson, alles an einem Ort |
| 23.10.2026 | Zugangsdaten nur in `includes/config.local.php`, nie in git | Passwörter gehören nicht ins Repository |
| 06.11.2026 | Ernährungsplan in der Datenbank (`conditions`, `plan_steps`, `product_conditions`), 14 Diät-Produkte | Pläne ohne Code-Änderung pflegbar |
| 12.12.2026 | Claude arbeitet auf Branches, merged selbst auf main und pusht (ohne auf mich zu warten); nur bei roten Tests melden statt mergen | schneller fertig, ich muss nicht jeden PR selbst mergen |
| 06.11.2026 | Änderungen direkt im lokalen Ordner `C:\Users\qhuyn\Desktop\Web-App-projects\tierfutter-shop` | dort arbeite ich, kein Hin- und Herkopieren |
| 12.12.2026 | Website läuft nur noch bei alwaysdata (Plan Free); lokal nur MySQL 8 + Workbench | kein Budget; alwaysdata erlaubt Stored Procedures; Anleitungen für Workbench, FileZilla, phpMyAdmin |
| 20.11.2026 | Admin-Bereich mit festen Aktionen statt freiem SQL-Feld, 3 Admins (ich + 2 Teammitglieder) | freies SQL könnte den Shop mit einem Tippfehler löschen |
| 27.11.2026 | Stored Procedures in `database/procedures.sql`, PHP ruft sie mit `DB_PROCEDURES = true` auf; Prepared Statements bleiben als Notlösung | Logik in der Datenbank vorführbar, Shop läuft auch ohne Prozeduren weiter |
| 27.11.2026 | SQL-Editor im Admin nur für `CALL sp_…`, Server baut den Aufruf mit Platzhaltern neu | Prozeduren vorführen, ohne freies SQL |
| 12.12.2026 | .md-Dateien enthalten nur den aktuellen Stand; Veraltetes wird gelöscht, nicht als „früher“ behalten | Doku soll schnell und eindeutig zeigen, wie es jetzt ist |
| 12.12.2026 | Support-Funktion Umfang B: FAQ aus DB + Anfrage-Formular (auch Gäste) + „Meine Anfragen“ mit Antworten/Status + Admin-Ansicht; keine E-Mails; Claude schreibt Beispiel-FAQ (vom Nutzer an Claude delegiert) | passt zum bestehenden Muster (wie Meine Bestellungen/Admin), Gast-Bestellung gibt es auch, kein E-Mail-Versand nötig |
| 25.12.2026 | Ganze Seite auf Produktions-Niveau: ruhige Gestaltung ohne Zierzeichen/Emojis in der Bedienung, wirklich benutzerfreundlich, SEO (Titel, strukturierte Daten, robots/sitemap, kleine Bilder) | soll nicht „nach KI“ aussehen und bei Google gefunden werden |
| 27.12.2026 | Neugestaltung „ruhig & hochwertig“: weiss, Tannengrün als einzige Akzentfarbe, feine Linien, Schriften Inter + Source Serif 4 (lokal), keine Grossbuchstaben-Etiketten/Mittelpunkte/Pillen/Emojis; gezeichnete Packungen bleiben als Platzhalter (keine echten Produktfotos); Packung hüpft beim Überfahren | Seite soll professionell und nicht „nach KI“ aussehen |
| 25.12.2026 | Wartungsmodus mit freundlicher Wartungsseite (Admin-Knopf oder Datei `wartung.an`), freundliche Fehlerseiten statt „404“; Admins sehen den Shop während der Wartung als Vorschau | Kunden sollen beim Bearbeiten/Hochladen keine Fehlerseiten sehen |
| 25.12.2026 | Support-Anfragen: Admin kann löschen; erledigte Anfragen werden 12 Monate nach der letzten Änderung automatisch gelöscht | Datenschutz (nur so lange aufbewahren wie nötig) und Übersicht |
| 25.12.2026 | Daten-Sicherheit wird bei jeder grossen Prüfung mitgeprüft (Agent `sicherheits-pruefer`); gefundene Gefahren sichert Claude selbst ab | Kundendaten und Shop sollen gegen Angriffe geschützt sein |
| 25.12.2026 | Löschfristen: Login-Protokoll (mit IP) nach 6 Monaten löschen, IP-Adresse von Support-Anfragen nach 1 Tag leeren | Datenschutz: IP nur so lange speichern wie nötig |
| 25.12.2026 | Bei jeder neuen Arbeit prüfen die passenden Agenten (immer clean-code, dazu funktions-, optik-, tempo-, sicherheits-pruefer je nach Art), bevor „fertig“ gemeldet wird; kein Spaghetti-Code | Fehler früh finden, sauberer Code |
| 26.12.2026 | „Passwort vergessen“ mit Einmal-Link per E-Mail (Ausnahme zu „keine E-Mails“ beim Support); Absender richtet Quang bei alwaysdata ein | so machen es echte Shops, Kunden helfen sich selbst |
| 25.12.2026 | Upload-Paket geordnet: `1_naechstes-update/`, `2_neuinstallation/`, `3_schon-eingespielt/` | beim Hochladen sofort klar, was gilt |
| 27.12.2026 | Support-Grenze (5 pro Stunde): Angemeldete zählen nur pro Konto, Gäste pro IP; dafür höchstens 50 neue Konten und 50 Support-Anfragen aller Konten pro Anschluss in 15 Minuten | eine Schulklasse am gleichen Anschluss soll sich nicht gegenseitig sperren; Schutz vor Absturz und Ausnutzung |
| 28.12.2026 | Support-Antworten: höchstens 200 pro Anschluss in 15 Minuten, alle Konten zusammen | ohne Grenze könnten viele Konten die Datenbank mit Nachrichten füllen (Quang: einbauen, wenn nötig) |
| 11.12.2026 | Projekt-Ordnung (STAND/ENTSCHEIDE/verlauf/archiv) nach Skill „projekt-start“; bestehende CLAUDE.md ergänzt statt ersetzt | effizient weiterarbeiten nach neuer Sitzung |
