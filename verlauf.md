# Tierfutter-Shop – Verlauf

## Nachtrag 25.12.2026 (5) – Kompakter und Animationen
Wunsch: UX/UI kompakter, Animationen dazu, SEO und Benutzerfreundlichkeit bleiben gewährleistet. Kompakt: kleinere Abstände überall, Hero/Karten/Formulare dichter; Handy: Navigation als eine Wischzeile mit weichem Rand, Startbereich ohne Bild (390 px: 696 → 357 px hoch), auf 320 px nur Logo im Kopf. Bewegung: Scroll-Einblenden von Bereichen und Karten (IntersectionObserver, gestaffelt pro Reihe, Klassen danach wieder entfernt), Karten-Hover, Warenkorb hüpft, Menü/Dialog/Meldung/FAQ gleiten auf. Nur opacity/transform; ohne JS, beim Drucken und bei „Bewegung reduzieren“ alles sofort sichtbar; Hero bewusst ohne Animation (LCP). Gleiches Update wie „Support-Anfragen löschen“.

## Nachtrag 25.12.2026 (4) – Support-Anfragen löschen
Frage von Quang: Sollte man Anfragen löschen können? Ja (Datenschutz, Übersicht). Entscheid A + B: Knopf „Anfrage löschen“ in der Admin-Ansicht (mit Rückfrage, Nachrichten werden mitgelöscht) und automatisches Löschen erledigter Anfragen 12 Monate nach der letzten Änderung (läuft beim Öffnen der Admin-Liste und bei jeder neuen Anfrage mit, ohne Zeitplan). Neue Prozeduren `sp_support_loeschen`, `sp_support_aufraeumen` (jetzt 37). Datenschutzerklärung nennt die Frist. Getestet in beiden Modi (gleiche Antworten), Schutz (CSRF, nur Admin), Ausfall-Test (Prozedur fehlt → Shop läuft weiter), Klicktest im Browser.

## Nachtrag 25.12.2026 (3) – Update online
Quang hat das gemeinsame Update eingespielt: Wartung per FileZilla (`wartung.aus` → `wartung.an`), SQL in phpMyAdmin, alle Dateien hochgeladen (66 erfolgreiche Übertragungen), im Admin-Bereich getestet und „Wartung beenden“ geklickt. Der Wartungsmodus läuft damit auch auf alwaysdata. Upload-Ordner nach `3_schon-eingespielt/`.

## Nachtrag 25.12.2026 (2) – Produktions-Niveau, SEO, Wartungsmodus
Wunsch: ganze Seite auf Produktions-Niveau, wirklich benutzerfreundlich, SEO, und beim Bearbeiten keine „404“ für Kunden, sondern eine freundliche Wartungsmeldung. Umgesetzt: fester Kopfbereich, „Zum Inhalt springen“, Fokusrahmen, Zierzeichen (↗ ♡ ♧ ⌂ ↺ ✓ ⚠️) durch Linien-Symbole ersetzt, Produktknopf „In den Warenkorb“ mit Bestätigung, Sortieren nach Preis/Name, gleich hohe Karten, Schliessen-Knöpfe als Symbol, Hinweisleiste mit echten Vorteilen. SEO: Titel/Beschreibung, `de-CH`, canonical, Open Graph, schema.org PetStore + Produkte (ItemList), `robots.txt`, `sitemap.xml`, Überschriften-Reihenfolge (Fusszeile ohne h4, Filter als h2). Tempo: Logo 763 KB → 3–37 KB (PNG/WebP), Browser-Cache 30 Tage, Komprimierung. Wartung: `wartung.html` (503 + Retry-After), `404.html` (auch für 403), `api/wartung.php`, Admin-Schalter `api/admin/wartung.php` mit Vorschau-Cookie, Fallback `wartung.aus`/`wartung.an`. Admin: Login ohne Schloss-Emoji, Knöpfe „SQL-Editor (CALL)“/„Support-Anfragen“, gemeinsame `callAdmin()` statt doppelter Fetch-Funktionen. Getestet mit Apache 2.4 + PHP-CGI + MariaDB (wie alwaysdata): Wartung an/aus, Ausnahmen, Vorschau-Cookie, CSRF/Login-Schutz, Fehlerseiten; Browser 320/390/1280 px; Optik-Prüfer.

## Nachtrag 25.12.2026 – Kopfbereich, Antwort-Zahl, Upload-Paket geordnet
Wunsch: Kopfbereich sah mit 7 runden Knöpfen überladen aus („nach KI“), Kunden sollen merken, wenn der Support geantwortet hat, Upload-Ordner war unübersichtlich. Neu: Gäste sehen Registrieren/Anmelden + Warenkorb, Eingeloggte einen Konto-Knopf (Initialen, Vorname) mit Menü (Bestellungen, Ernährungspläne, Support-Anfragen, Admin-Bereich nur für Admins, Abmelden; Escape, Klick daneben, Pfeiltasten). Warenkorb mit Zahl statt „(0)“. Link „Admin“ unten auf der Seite. Im Anmelde-Dialog Wechsel „Noch kein Konto? Registrieren“. Neue Spalte `support_tickets.customer_unread` (`update_support_ungelesen.sql`), Prozeduren `sp_support_ungelesen`/`sp_support_gelesen` (jetzt 35), oranger Punkt + Zahl, „Neue Antwort“ an der Anfrage. Getestet mit MariaDB 11.4 + PHP 8.3: API in beiden Modi, Update auf altem Stand (zweimal), Online-Dateien wie phpMyAdmin, Ausfall-Test (Spalte fehlt → verständliche Meldung, Zahl bleibt weg), Klicktest im Browser, Handy 320/390/768 px. Fehler gefunden und behoben: Klasse `.empty` des Shops machte die Warenkorb-Zahl riesig (→ `.is-zero`). Optik-Prüfer (6 Grössen, Gast/Kunde/Admin, 219 Fotos): Fusszeilen-Links waren nur 12 px hoch → jetzt Tippflächen; offenes Konto-Menü und Spam-Schutz-Feld als gewollt in `bekannt.txt`; übrig bleibt nur ein Scheinbefund (Testkonto heisst „Admin P“, Ersatzsuche trifft den versteckten Vornamen), von Hand mit Playwright geprüft. Upload-Paket neu: `1_naechstes-update/`, `2_neuinstallation/` (aktuelle ganze Website + DB), `3_schon-eingespielt/`, `LIESMICH.md`; Altes nach `archiv/online-upload-alwaysdata-alt/`.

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

## Aus STAND.md verschoben (25.12.2026)
- ✅ 27.11. API-Dateien nach Thema in Unterordner sortiert (PR #12).
- ✅ 27.11. PHP ruft Stored Procedures mit `CALL` auf, Schalter `DB_PROCEDURES` (PR #13).
- ✅ 27.11. SQL-Editor im Admin: Klartext-Passwort wird gehasht, Prozedur `sp_rolle_aendern` (PR #14).
- ✅ 11.12. Optik-Prüfer erster Lauf: 3 Fehler repariert (AGB-Titel auf 320 px, Admin „Neue Tabelle“ auf dem Handy, Sprechblase über dem Logo), danach 0 Befunde.
- ✅ 11.12. Projekt-Grundordnung angelegt (STAND, ENTSCHEIDE, verlauf, archiv, AGENTS, docs/projekt-konzept.md, Optik-Prüfer).
