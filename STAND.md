# Tierfutter-Shop – Stand
Stand: 28.12.2026

## Jetzt
- Shop läuft live **nur bei alwaysdata**: https://tierfutter-shop.alwaysdata.net (Plan Free, PHP 8, MariaDB). PHP ruft die 45 Stored Procedures aus `database/procedures.sql` auf (`DB_PROCEDURES = true`). Upload-Paket: `online-upload-alwaysdata/` (lokal, nicht in git), geordnet in `1_naechstes-update/`, `2_neuinstallation/`, `3_schon-eingespielt/` (Übersicht `LIESMICH.md`).
- Support: Menüpunkt „Support“ mit FAQ und Anfrage-Formular (auch Gäste), „Support-Anfragen“ im Admin-Bereich. Online seit 25.12.
- Online seit 25.12. (von Quang eingespielt, SQL importiert, Wartung danach beendet): ganze Seite auf Produktions-Niveau (fester Kopf, Sortieren, „In den Warenkorb“ mit Bestätigung, Linien-Symbole statt Zierzeichen, SEO mit strukturierten Daten/robots/sitemap, Logo 760 KB → wenige KB), Wartungsmodus (Admin-Knopf oder `wartung.an`) mit freundlicher Wartungsseite, Seite „nicht gefunden“ statt 404. Dazu Kopfbereich mit Konto-Menü (Bestellungen, Ernährungspläne, Support-Anfragen, Admin-Bereich, Abmelden), Warenkorb mit Zahl, oranger Punkt + Zahl bei neuer Support-Antwort (Spalte `support_tickets.customer_unread`, 2 neue Prozeduren), Wechsel Anmelden/Registrieren im Dialog, Link „Admin“ unten auf der Seite.
- Online seit 25.12. (zweites Update, von Quang eingespielt und getestet, 39 Prozeduren): Support-Anfragen löschen + automatisch nach 12 Monaten, kompaktere Gestaltung mit Animationen, Reparaturen aus /alles-pruefen, Warenkorb mit Menge eintippen, „Warenkorb leeren“ und „Neu laden“, neues Design mit Kategorie-Kacheln und Foto im Startbereich.
- Online seit 25.12. (drittes Update, von Quang eingespielt und getestet, 41 Prozeduren): Sicherheit aus /alles-pruefen (Anmelde-Bremse, sichere Wartungs-Vorschau, Sicherheits-Kopfzeilen, gesperrte Dateien, Grenzen), Löschfristen für IP-Adressen, Reparaturen aus Funktion/Optik/Tempo. `.htaccess` mit `Options -Indexes` läuft bei alwaysdata ohne Fehler.
- Online seit 26.12. (von Quang eingespielt und getestet): Abmeldung nach 30 Minuten Leerlauf, Wartungs-Vorschau an die Admin-Sitzung gebunden, Löschfristen auch ohne Login, Hosting-Absatz in der Datenschutzerklärung, `config.php` in Bausteine geteilt.
- Online seit 26.12. (von Quang eingespielt und getestet, 45 Prozeduren, 18 Tabellen): „Passwort vergessen“ mit Link per E-Mail; Absender `tierfutter-shop@alwaysdata.net` (`MAIL_FROM` in der Server-`config.local.php`).
- Online seit 28.12. (Dateien von Claude mit FileZilla hochgeladen, SQL von Quang importiert, „es hat alles geklappt“): Neugestaltung „ruhig & hochwertig“, Ergebnisse aus /alles-pruefen, neue Grenzen für Support und Registrierung, Admin-Zugang während der Wartung.
- Online seit 28.12. (von Claude mit FileZilla hochgeladen, 3 Dateien, Grössen auf dem Server geprüft, Shop lädt Produkte): Grenze für Support-Antworten. Kein Update ausstehend.
- Admin-Bereich (`admin.html`) mit Datenbankverwaltung, SQL-Editor (nur `CALL sp_…`) und Support. Admins: Quang, Aiyana, Dmitri.
- Lokale Testwerkzeuge: PHP 8.3 portable in `C:\Users\qhuyn\tools\php83` (Details in CLAUDE.md).
- Lokal: MySQL 8 + Workbench für die Datenbank; die Website läuft nur online.
- Die .md-Dateien beschreiben nur den aktuellen Stand (Regel seit 12.12.2026).

## Offene Fragen an mich
- (keine)

## Offen
### Als Nächstes
- [ ] **Quang entscheiden:** „Passwort vergessen“ auch während der Wartung direkt im Admin-Bereich (heute: Team-Mitglied oder FileZilla)?
- [ ] **Nutzer:** im Admin in `login_log` prüfen, ob Handy (Mobilfunk) und WLAN verschiedene IP-Adressen haben (sonst teilen sich alle Kunden die Grenzen pro IP).
- [ ] **Nutzer (optional):** Website bei der Google Search Console anmelden und `sitemap.xml` einreichen (optional, beschleunigt das Finden).
- [ ] Admin-Rollen bei alwaysdata setzt der Nutzer selbst im SQL-Editor der Website: `CALL sp_rolle_aendern(<user_id>, 'admin');` (Aiyana und Dmitri müssen sich zuerst im Shop registrieren).


### Später / Ideen
- Support-Liste im Admin seitenweise (z. B. 100 pro Seite) und „alle Anfragen dieses Kontos löschen“.
- Prüfen, ob Bestellungen eine Mengen-Grenze pro Anschluss brauchen.

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 28.12. Support-Antworten: höchstens 200 pro Anschluss in 15 Min. (alle Konten zusammen); sicherheits-pruefer: abgelehnte Antworten auf volle Anfragen zählen nicht, sonst hätte ein Konto die Nachbarn gesperrt; clean-code: doppelter Meldungstext weg; 272 Tests grün.
- ✅ 28.12. Datenbank-Passwort bei alwaysdata geändert (Quang).
- ✅ 27.12. Wartung: abgemeldete Admins kommen wieder hinein (Link auf der Wartungsseite und im Anmeldefenster, Hinweis bei vergessenem Passwort); Abmelden geht auch in der Wartung; Zurück-Knopf zeigt nach dem Abmelden keine alten Konto-/Admin-Daten; Login-Meldung auch auf niedrigen Bildschirmen sichtbar. Geprüft von 4 Agenten; 268 Tests grün.
- ✅ 27.12. Zweite Support-Grenze: alle Konten eines Anschlusses zusammen höchstens 50 neue Anfragen in 15 Min.; vom sicherheits-pruefer dazu repariert: „Meine Support-Anfragen“ stürzte bei rund 100 vollen Anfragen ab (jetzt höchstens 1000 Nachrichten), gleichzeitige Antworten umgingen die 50 pro Anfrage; 248 Tests grün.
- ✅ 27.12. Support-Grenze neu: Angemeldete pro Konto, Gäste pro IP; Registrierungs-Grenze 50 pro IP in 15 Min.; vom sicherheits-pruefer zusätzlich geschlossen: gleichzeitige Anfragen (Support 26 statt 5, Passwort-Links 5 statt 3), IPv6 zählt pro Netz, IP nur noch bei Gästen gespeichert; clean-code: Prozedur nutzt den Index; 242 Tests grün.
- ✅ 27.12. Neugestaltung „ruhig & hochwertig“ (Plan von Quang freigegeben): `style.css` neu und geordnet, Schriften Inter + Source Serif 4 lokal, ohne Grossbuchstaben-Etiketten/Mittelpunkte/Pillen/Emojis/Sprechblase, Sortiment als Regal, Fusszeile in Spalten, 404/Wartung angepasst; geprüft von optik-pruefer (8 Fehler) und clean-code; 228 Tests grün.
- ✅ 27.12. /alles-pruefen (5 Prüfer + Clean Code): Sicherheit – Bremse zählt pro Konto (Akzent-Schreibweise umging sie) und gleichzeitige Versuche (29 statt 10 kamen durch), überlange E-Mail kein 500; Funktion – Abmeldung mitten in Kasse/Plan/Support/Antwort öffnet das Anmeldefenster darüber, Eingaben bleiben (6 Funde); Tempo – Index `login_log.login_at` (Login/Besuch bei 300 000 Zeilen 280 → 15 ms), Bremse räumt höchstens 1×/Minute auf, Filter-Tippen 187 → 20 ms auf schwachem Handy; Optik – Warenkorb-Knöpfe einzeilig, lange Meldungen länger sichtbar; Produkt-Hüpfen sichtbar gemacht. 214 Tests grün.
- ✅ 26.12. „Passwort vergessen“ (Link per E-Mail, 60 Min., einmal; Tabelle `password_resets`, 4 Prozeduren → 45), geprüft von funktions-, sicherheits-, optik-pruefer und clean-code (u. a. alte Sitzungen enden nach Passwortwechsel, Grenze pro IP, kein Name in der E-Mail, Sortierung der Prozedur-Parameter, Sackgasse bei benutztem Link, Weg zum Support); 172 Tests grün.
- ✅ 26.12. `database/update_ernaehrungsplan.sql` läuft auch auf MySQL 8 (information_schema + PREPARE statt `ALTER … IF [NOT] EXISTS`), Spalte `icon` immer utf8mb4; clean-code geprüft; auf MariaDB in 4 Fällen getestet (MySQL 8 selbst nicht installiert → Quang kann es in Workbench bestätigen).
- ✅ 26.12. Drei Vorschläge umgesetzt + von clean-code, sicherheits-pruefer, optik-pruefer geprüft: Wartungs-Vorschau an die Admin-Sitzung gebunden (Abmelden im Shop/Admin, Leerlauf, Browser zu → Schlüssel weg), Hosting-Absatz in `datenschutz.html`, `config.php` in Bausteine geteilt (`anmelde_bremse.php`, `datenschutz.php`, `wartung_vorschau.php`); Fokus nach Abmelden auf „Anmelden“; `script.js?v=20`; 134 Tests grün.
- ✅ 26.12. Agenten-Prüfung der neuen Teile (Quangs Regel): clean-code entwirrt (keine versteckte Nebenwirkung mehr in `support_cleanup()`, Start-Reihenfolge an einer Stelle, `ensure_cart_and_log_login()`); sicherheits-pruefer: Fristen greifen auch, wenn nur Gäste kommen (einmal pro Besuch), Zähler-Dateien der Anmelde-Bremse werden mit gelöscht; Leerlauf-Abmeldung ohne Lücke. 122 Tests grün.
- ✅ 25.12. Abmeldung nach 30 Minuten ohne Aktivität (Shop und Admin), weil die Server-Aufräumung bei alwaysdata zu selten läuft (Quangs Test: nach 30 Min. noch angemeldet); 3 Tests, 118 grün; Update `2026-12-25-leerlauf` bereit.
- ✅ 25.12. HTTPS im alwaysdata-Panel erzwungen (Quang): `http://` leitet immer auf `https://` um; HSTS aus `.htaccess` greift damit.
- ✅ 25.12. Löschfristen für IP-Adressen: Login-Protokoll nach 6 Monaten löschen, Support-IP nach 1 Tag leeren (bei jedem Login und beim Support-Aufräumen, 2 neue Prozeduren → 41), in `datenschutz.html`; Test `test_datenschutz.py`, 112 grün.
- ✅ 25.12. /alles-pruefen mit Daten-Sicherheit (5 Prüfer + Clean Code): Anmelde-Bremse (10 Fehlversuche pro E-Mail / 100 pro IP in 15 Min.), Wartung nicht mehr per selbst gesetztem Cookie umgehbar, Sicherheits-Kopfzeilen + mehr gesperrte Dateien in `.htaccess`, Session-Fixation-Schutz, Grenzen 256 KB / 100 Zeilen; zwei Fenster bestellen nur Angezeigtes, Gast-Warenkorb zwischen Tabs, 8 Sackgassen weg; 7 Optik-Fehler mit langen Texten; Riesen-Listen 8 s → 0,03 s, Handy lädt das versteckte Foto nicht mehr, Konto erscheint eine Server-Runde früher. 110 Tests grün (beide Modi + Apache). Neuer Agent `sicherheits-pruefer`.
- ✅ 25.12. Foto im Startbereich: Hund am Napf von Ayla Verschueren (Unsplash-Lizenz, in `LIZENZEN.md`), auf 4:3 zugeschnitten, 420/840 px als WebP/JPG (9–57 KB statt 1,7 MB).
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
