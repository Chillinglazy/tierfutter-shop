# Tierfutter-Shop – Stand
Stand: 25.12.2026

## Jetzt
- Shop läuft live **nur bei alwaysdata**: https://tierfutter-shop.alwaysdata.net (Plan Free, PHP 8, MariaDB). PHP ruft die 39 Stored Procedures aus `database/procedures.sql` auf (`DB_PROCEDURES = true`). Upload-Paket: `online-upload-alwaysdata/` (lokal, nicht in git), geordnet in `1_naechstes-update/`, `2_neuinstallation/`, `3_schon-eingespielt/` (Übersicht `LIESMICH.md`).
- Support: Menüpunkt „Support“ mit FAQ und Anfrage-Formular (auch Gäste), „Support-Anfragen“ im Admin-Bereich. Online seit 25.12.
- Online seit 25.12. (von Quang eingespielt, SQL importiert, Wartung danach beendet): ganze Seite auf Produktions-Niveau (fester Kopf, Sortieren, „In den Warenkorb“ mit Bestätigung, Linien-Symbole statt Zierzeichen, SEO mit strukturierten Daten/robots/sitemap, Logo 760 KB → wenige KB), Wartungsmodus (Admin-Knopf oder `wartung.an`) mit freundlicher Wartungsseite, Seite „nicht gefunden“ statt 404. Dazu Kopfbereich mit Konto-Menü (Bestellungen, Ernährungspläne, Support-Anfragen, Admin-Bereich, Abmelden), Warenkorb mit Zahl, oranger Punkt + Zahl bei neuer Support-Antwort (Spalte `support_tickets.customer_unread`, 2 neue Prozeduren), Wechsel Anmelden/Registrieren im Dialog, Link „Admin“ unten auf der Seite.
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung, SQL-Editor (nur `CALL sp_…`) und Support. Admins: Quang, Aiyana, Dmitri.
- Lokale Testwerkzeuge: PHP 8.3 portable in `C:\Users\qhuyn\tools\php83` (Details in CLAUDE.md).
- Lokal: MySQL 8 + Workbench für die Datenbank; die Website läuft nur online.
- Die .md-Dateien beschreiben nur den aktuellen Stand (Regel seit 12.12.2026).

## Offene Fragen an mich
- (keine)

## Offen
### Als Nächstes
- [ ] **Nutzer:** Update einspielen nach `online-upload-alwaysdata/1_naechstes-update/2026-12-25-loeschen-kompakt-animation/ANLEITUNG.md` (Support-Anfragen löschen + automatisch nach 12 Monaten, kompaktere Gestaltung, Animationen, Funktions-Reparaturen und Clean Code aus /alles-pruefen, „Neu laden“, Menge eintippen und „Warenkorb leeren“ im Warenkorb, neues Design). Danach Ordner nach `3_schon-eingespielt/`.
- [ ] **Quang:** Foto für den Startbereich auswählen (Unsplash ohne „Unsplash+“ oder Pexels, Querformat, ruhiger Hintergrund), als `assets/hero-foto.jpg` speichern und den Link zur Fotoseite schicken → Claude prüft die Lizenz, trägt es in `LIZENZEN.md` ein, verkleinert und ersetzt den Platzhalter.
- [ ] **Nach dem Upload (Quang):** einmal als Kunde anmelden, ca. 30 Minuten warten, dann „In den Warenkorb“: Es muss „Deine Anmeldung ist abgelaufen“ mit Knopf „Anmelden“ erscheinen (live nicht von hier prüfbar).
- [ ] **Nutzer (nach dem Upload):** Website bei der Google Search Console anmelden und `sitemap.xml` einreichen (optional, beschleunigt das Finden).
- [ ] `database/update_ernaehrungsplan.sql` enthält noch MariaDB-only `ALTER … IF [NOT] EXISTS` → MySQL-8-tauglich machen.
- [ ] Admin-Rollen bei alwaysdata setzt der Nutzer selbst im SQL-Editor der Website: `CALL sp_rolle_aendern(<user_id>, 'admin');` (Aiyana und Dmitri müssen sich zuerst im Shop registrieren).


### Später / Ideen
- [ ] „Passwort vergessen“ (optional, falls Zeit bleibt).

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 25.12. Neues Design (Ideen von hyperui.dev/colorlib.com, eigener Code): Kopf in einer Zeile, Startbild im Rahmen (Platzhalter), Kategorie-Kacheln, Karten mit Schild, neue Warenkorb-Zeilen; 46 Tests grün, Optik-Prüfer 270 Fotos ohne echte Befunde.
- ✅ 25.12. Warenkorb: Menge eintippen, „Warenkorb leeren“ mit Rückfrage im Fenster, „Neu laden“ vom Konto-Menü in den Warenkorb verschoben; 2 neue Prozeduren (jetzt 39), 44 Tests grün in beiden Modi.
- ✅ 25.12. Handy: runde Schritt-Nummer im Ernährungsplan wurde bei umbrechender Überschrift oval gedrückt (`.step-no` jetzt `flex: none`), geprüft 320–430 px.
- ✅ 25.12. Konto-Menü „Warenkorb neu laden“: Lädt der Warenkorb nach dem Anmelden nicht, bleibt man angemeldet, der Warenkorb sagt das (statt „leer“) und lädt per Knopf neu, Gast-Warenkorb wird dabei übernommen; Test dazu (jetzt 38, grün in beiden Modi).
- ✅ 25.12. /alles-pruefen (Funktion + Clean Code): 13 Sackgassen/fehlende Rückmeldungen repariert, 36 automatische Tests in `tools/tests/` (grün in beiden Modi), Code aufgeräumt (style.css 2155 → 1990 Zeilen ohne doppelte Regeln, kleine Funktionen, gemeinsame Prüfungen, Admin ohne Zierzeichen), Optik vorher/nachher gleich.
- ✅ 25.12. Kompaktere Gestaltung (Handy: Startbereich halb so hoch, Navigation eine Zeile) und dezente Animationen, SEO-sicher; Browser- und Optik-Test.
- ✅ 25.12. Support-Anfragen löschen (Admin-Knopf) und automatisch nach 12 Monaten (erledigt), Datenschutzerklärung ergänzt; getestet in beiden Modi + Ausfall-Test.
- ✅ 25.12. Update „Produktion + Wartung“ online eingespielt (Quang); Wartungsmodus über FileZilla und Admin-Knopf funktioniert live.
- ✅ 25.12. Ganze Seite auf Produktions-Niveau + SEO, Wartungsmodus und freundliche Fehlerseiten; getestet auf Apache (wie alwaysdata) und mit dem Optik-Prüfer.
- ✅ 25.12. Kopfbereich neu (Konto-Menü, Warenkorb-Zahl, Handy 320/390 px in einer Zeile), Zahl bei neuen Support-Antworten, getestet in beiden Modi + Ausfall-Test; Upload-Paket neu geordnet.
- ✅ 25.12. Support-Update vom 12.12. ist online (Quang).
- ✅ 12.12. Support-Funktion gebaut (3 Tabellen, 8 Prozeduren, `api/support/`, `api/admin/support.php`), getestet in beiden Modi (API, Browser, Handy 320/390 px, Ausfall-Test); Upload-Paket erstellt.
- ✅ 12.12. Adresse https://tierfutter-shop.alwaysdata.net in die Doku; altes InfinityFree-Paket nach `archiv/online-upload-infinityfree/` (nicht in git).
- ✅ 12.12. Doku auf „nur alwaysdata“ umgestellt: InfinityFree, XAMPP und alte Anleitungen aus allen .md-Dateien, Kommentaren und Meldungen entfernt.
