# Tierfutter-Shop (Schulprojekt)

Kleiner Online-Shop für Tierfutter mit Registrierung, Login, Warenkorb,
Bestellung, Ernährungsplan und Support. Der Shop ist eine einzige Seite (`index.html`), dazu kommen
AGB und Datenschutzerklärung. Bestellen geht mit Konto oder als Gast.

- **Frontend:** HTML, CSS, JavaScript (ohne Framework, ohne Build)
- **Backend:** PHP 8 mit PDO
- **Datenbank:** MariaDB bei alwaysdata (lokal zum Üben MySQL 8), mit 45 Stored Procedures

---

## Ziel und Anforderungen

Ziel ist ein kleiner Webshop für Tierfutter. Die Startseite `index.html` ist
gleichzeitig der Shop: Man wählt dort direkt Produkte aus, legt sie in den
Warenkorb und bestellt. Auch nach dem Login bleibt man auf dieser Seite.

**Anforderungen**
- Registrierung mit Name, E-Mail und Passwort
- Login mit E-Mail und Passwort
- Passwörter nur als Hash speichern (`password_hash` / `password_verify`)
- Kardinalitäten im Datenmodell sauber abbilden (1 : 1, 1 : N, N : M)
- Technik: PHP mit PDO (Standard, nicht vorgegeben)
- Weitere Funktionen sind freiwillig, es gibt keine Vorgaben der Lehrperson

**Umgebung**
- Website: online bei **alwaysdata** (Gratis-Plan *Free*, PHP 8, MariaDB),
  Adresse https://tierfutter-shop.alwaysdata.net. Die PHP-Dateien rufen dort die
  Stored Procedures aus `database/procedures.sql` auf.
- Dateien hochladen mit FileZilla (FTP) in den Ordner `www/`, Online-Datenbank
  verwalten mit phpMyAdmin (https://phpmyadmin.alwaysdata.com).
- Lokal: MySQL Community Server 8 mit MySQL Workbench, nur für die Datenbank
  (SQL-Datei öffnen, Blitz-Symbol). Die Website selbst läuft nur online.
- Alle SQL-Skripte laufen mit MySQL 8 und MariaDB.

---

## Projektstand

| Bereich | Stand |
|---|---|
| Landingpage mit Produktfilter (`index.html`, `css/style.css`, `js/script.js`) | ✅ fertig |
| Produkte aus der Datenbank (`api/shop/products.php`), Änderung in der Datenbank sofort sichtbar | ✅ fertig |
| Datenbankschema mit echten Produkten (`database/schema.sql`) | ✅ fertig, mit MySQL 8 und MariaDB getestet |
| Registrierung (Name, E-Mail, Passwort) | ✅ fertig |
| Login / Logout mit Session und Login-Protokoll | ✅ fertig |
| Warenkorb in der Datenbank (eingeloggt) | ✅ fertig |
| Gast-Warenkorb im Browser, Übernahme beim Login | ✅ fertig |
| Kopfbereich: eingeloggt ein Konto-Menü (Bestellungen, Ernährungspläne, Support-Anfragen, Admin-Bereich für Admins, Abmelden), Warenkorb mit Anzahl | ✅ fertig |
| Fester Kopfbereich, Produkte sortieren, „In den Warenkorb“ mit Bestätigung, ruhige Linien-Symbole statt Zierzeichen | ✅ fertig |
| Wartungsmodus (Admin-Knopf oder Datei `wartung.an`) und freundliche Fehlerseiten statt „404“ | ✅ fertig |
| SEO: Titel/Beschreibung, strukturierte Daten, `robots.txt`, `sitemap.xml`, kleine Bilder, Browser-Cache | ✅ fertig |
| Bestellung mit Kontaktdaten, Lieferadresse und Zahlungsart (auch als Gast) | ✅ fertig |
| Pflicht-Zustimmung zu AGB und Datenschutz, Newsletter freiwillig | ✅ fertig |
| "Meine Bestellungen" für eingeloggte User | ✅ fertig |
| Ernährungsplan für 7 Krankheiten/Kategorien mit passenden Produkten (`api/ernaehrungsplan/diet_plan.php`) | ✅ fertig |
| 14 Diät-Produkte (Hund und Katze) für den Ernährungsplan | ✅ fertig |
| Ernährungsplan oben auf der Startseite, Auswahl mit Kacheln, Knopf im Hero-Bereich | ✅ fertig |
| "Meine Pläne": Ernährungspläne im Kundenkonto speichern, anzeigen, löschen (`api/ernaehrungsplan/saved_plans.php`) | ✅ fertig |
| Mehrere Krankheiten gleichzeitig wählen: kombinierter Plan mit Hinweisen zu Kombinationen | ✅ fertig |
| AGB- und Datenschutz-Seite (Mustertexte) | ✅ fertig |
| Support: häufige Fragen (FAQ aus der Datenbank), Anfrage-Formular auch für Gäste, "Anfragen" mit Verlauf und Antworten für Kunden, Support-Ansicht im Admin-Bereich (`api/support/`, `api/admin/support.php`) | ✅ fertig |
| Zahl bei "Meine Support-Anfragen", wenn der Support geantwortet hat und der Kunde es noch nicht gesehen hat | ✅ fertig |
| Support-Anfragen löschen (Admin) und erledigte Anfragen nach 12 Monaten automatisch löschen (Datenschutz) | ✅ fertig |
| Neugestaltung „ruhig & hochwertig“ mit eigenen Schriften, dezente Animationen (ohne Nachteile für SEO und Bedienung) | ✅ fertig |
| Online bei alwaysdata (https://tierfutter-shop.alwaysdata.net), PHP ruft die Stored Procedures auf | ✅ online |
| Admin-Rolle und Datenbankverwaltung im Browser (`admin.html`, `api/admin/admin_db.php`), Link *Admin* unten auf der Seite (Admins zusätzlich im Konto-Menü) mit eigenem Admin-Login | ✅ fertig |
| SQL-Editor im Admin-Bereich: Stored Procedures mit `CALL` aufrufen, Ergebnisse als Tabelle (`api/admin/sql_editor.php`) | ✅ fertig |
| Echte Zahlung / Lieferung | ❌ nicht geplant (Schulprojekt) |
| "Passwort vergessen" | ⏳ optional, falls am Schluss noch Zeit bleibt |

---

## Online stellen (alwaysdata)

Die Website läuft bei **alwaysdata** (Gratis-Plan *Free*: 1 GB Speicher, ohne
Werbung, PHP und MariaDB). Dort darf man eigene Stored Procedures anlegen, und
die PHP-Dateien rufen die Abläufe mit `CALL` auf.

Alle Pfade im Code sind relativ (`api/shop/products.php`), der Shop läuft
deshalb direkt im Ordner `www/`. Die Zugangsdaten stehen getrennt vom Code in
`includes/config.local.php` (nicht in Git).

**Schalter `DB_PROCEDURES`:** In `includes/config.local.php` steht
`const DB_PROCEDURES = true;`. Dann rufen die PHP-Dateien die Prozeduren aus
`database/procedures.sql` auf (`db_call()` in `includes/config.php`). Steht dort
`false`, arbeiten dieselben Dateien mit Prepared Statements direkt in PHP. Das
ist die Notlösung, falls die Prozeduren einmal fehlen. Nur
`api/admin/admin_db.php` (Datenbankverwaltung) arbeitet immer mit normalem
SQL, weil Tabellen und Spalten dort erst zur Laufzeit feststehen.

### Ablauf

Ausführlich steht er in `ANLEITUNG.md` im lokalen Upload-Paket
`online-upload-alwaysdata/`. Das Paket ist nicht in Git, weil es die echten
Zugangsdaten enthält.

1. Konto auf alwaysdata.com (Plan *Free*), Website `<konto>.alwaysdata.net`,
   Root-Ordner `/www/`, PHP 8.1 oder neuer.
2. Im Panel *Databases → MySQL* eine Datenbank `<konto>_shop` anlegen.
3. In phpMyAdmin (https://phpmyadmin.alwaysdata.com) links die Datenbank
   anklicken und nacheinander importieren: `1_datenbank-import.sql` (=
   `schema.sql` ohne `CREATE DATABASE`/`USE`, der Datenbankname ist
   vorgegeben), dann `2_procedures-online.sql` (= `procedures.sql` ohne den
   festen Datenbanknamen `tierfutter_shop.`).
4. Dateien mit FileZilla in den Ordner `www/` hochladen: `index.html`,
   `admin.html`, `agb.html`, `datenschutz.html`, `404.html`, `wartung.html`,
   `wartung.aus`, `robots.txt`, `sitemap.xml`, `.htaccess`, `api/`, `css/`,
   `js/`, `assets/`, `includes/`. `index.html` muss direkt in `www/` liegen
   (nicht `www/www/`). Nicht hochladen: `.git/`, `database/`, `docs/`,
   `archiv/`, `tools/`, `Abgabe/`, die `.md`-Dateien.
5. `www/includes/config.local.php` mit Host `mysql-<konto>.alwaysdata.net`,
   Datenbank, Benutzer, Passwort und `DB_PROCEDURES = true` hochladen
   (Vorlage `config.local.example.php`).
6. Admins festlegen: im Shop registrieren, dann im Admin-Bereich
   `CALL sp_rolle_aendern(<user_id>, 'admin');` oder in phpMyAdmin
   `UPDATE users SET role = 'admin' WHERE email = '…';`.

**Update hochladen:** Nur die geänderten Dateien mit FileZilla in die
bestehenden Ordner unter `www/` ziehen. `www/includes/config.local.php`
**nie** überschreiben (dort steht das echte Datenbank-Passwort). Danach im
Browser **Strg + F5**.

### Fehlersuche

Der Shop zeigt Fehlerdetails absichtlich nicht im Browser. Am schnellsten
grenzt man einen Fehler ein, indem man die API direkt aufruft:
`https://tierfutter-shop.alwaysdata.net/api/shop/products.php`.

| Anzeige | Ursache | Lösung |
|---|---|---|
| `Serverfehler. Bitte später erneut versuchen.` | Keine Verbindung zur Datenbank oder Prozeduren fehlen | Host, Datenbankname, Benutzer und Passwort in `www/includes/config.local.php` prüfen (kein Platzhalter mehr drin). In phpMyAdmin prüfen, ob unter *Prozeduren* die `sp_…` stehen, sonst `2_procedures-online.sql` importieren. |
| `config.local.php fehlt` | Datei nicht hochgeladen | Datei nach `www/includes/` legen |
| Seite nicht gefunden (404) | Dateien im falschen Ordner, z. B. `www/www/` | Inhalt eine Ebene höher verschieben |
| `{"products":[]}` | Import in eine andere Datenbank | Links `<konto>_shop` anklicken, Import wiederholen |
| Umlaute kaputt (`Ã¼`) | Import ohne UTF-8 | Import wiederholen; jedes Skript beginnt mit `SET NAMES utf8mb4;` |
| Symbole im Ernährungsplan als `?` oder `??` | Tabellen mit Zeichensatz `latin1` statt `utf8mb4` | Online-Variante von `database/update_utf8mb4.sql` (ohne `USE`) importieren. `schema.sql` legt jede Tabelle ausdrücklich mit `utf8mb4` an. |
| Prozeduren-Import: „access denied“ | Benutzer darf keine Prozeduren anlegen | alwaysdata-Support fragen; bis dahin `DB_PROCEDURES = false` setzen |
| Neue Knöpfe/Änderungen fehlen nach dem Upload | Browser zeigt alte Dateien aus dem Cache | **Strg + F5** oder Inkognito-Fenster. `.htaccess` sagt dem Browser, HTML-Seiten nicht zwischenzuspeichern. |

---

## Ordnerstruktur

```
tierfutter-shop/
├── index.html          Die Shop-Seite
├── admin.html          Datenbankverwaltung (nur für Admins)
├── agb.html            AGB (Mustertext)
├── datenschutz.html    Datenschutzerklärung (Mustertext)
├── css/                Gestaltung
├── js/                 Verhalten im Browser
├── assets/             Bilder
├── api/                PHP-Dateien, die script.js per fetch aufruft
│   ├── konto/          Registrieren, Login, Logout, Session
│   ├── shop/           Produkte, Warenkorb, Bestellen, Meine Bestellungen
│   ├── ernaehrungsplan/ Ernährungsplan und gespeicherte Pläne
│   ├── support/        Häufige Fragen, Support-Anfragen der Kunden
│   └── admin/          Admin-Login, Datenbankverwaltung, SQL-Editor, Support
├── includes/           PHP-Dateien, die nur eingebunden werden (gesperrt): config, Bausteine, Support
├── database/           SQL-Skripte für Workbench und phpMyAdmin (gesperrt)
├── tools/optik/        Optik-Prüfer (klickt alles an, findet optische Fehler; nicht hochladen)
├── tools/tests/        Automatische Funktions-Tests (nur gegen eine Test-Datenbank; nicht hochladen)
├── docs/               Projekt-Konzept, Anleitung Optik-Prüfer (nicht hochladen)
├── archiv/             Sicherungen und alte Dateien (nicht hochladen)
├── .claude/agents/     KI-Agenten: Clean Code, Funktion, Optik, Tempo, Sicherheit
├── README.md           Projektdokumentation (gesperrt)
├── CLAUDE.md, AGENTS.md  Projektregeln für Claude / andere KI-Werkzeuge (gesperrt)
├── STAND.md            Aktueller Stand und offene Punkte (gesperrt)
├── ENTSCHEIDE.md       Entscheide mit Datum und Grund (gesperrt)
├── verlauf.md          Was wann gemacht wurde (gesperrt)
├── 404.html            Freundliche Seite „nicht gefunden“ (auch für gesperrte Adressen)
├── wartung.html        Wartungsseite (Wartungsmodus und Serverfehler)
├── wartung.aus         Schalter Wartungsmodus: in wartung.an umbenennen = eingeschaltet
├── robots.txt, sitemap.xml  Hinweise für Suchmaschinen
├── .htaccess           Sperrt Dateien, Fehlerseiten, Wartungsmodus, Browser-Cache
├── .gitignore          Dateien, die nicht in Git kommen
└── Tierfutter-Shop.code-workspace   VS-Code-Arbeitsbereich (gesperrt)
```

Regel: Der Browser darf nur die Website aufrufen, also die HTML-Seiten,
`css/`, `js/`, `assets/` und `api/`. Alles andere ist mit `.htaccess`
gesperrt: `includes/`, `database/`, `.md`-Dateien, die
VS-Code-Datei sowie versteckte Dateien und Ordner wie `.git` und
`.gitignore`. Gesperrte Adressen antworten mit 403 oder 404.

## Dateien

| Datei | Inhalt |
|---|---|
| `index.html` | Aufbau der Seite, Ernährungsplan, Filter, Support-Bereich, Dialoge für Warenkorb, Login/Registrierung, Bestellformular, Bestellungen, "Meine Pläne" und "Anfragen" |
| `admin.html`, `js/admin.js`, `css/admin.css` | Datenbankverwaltung für Admins: Tabellen anzeigen, Zeilen hinzufügen/bearbeiten/löschen, Tabellen erstellen/löschen, Spalten ergänzen/löschen, SQL-Editor für `CALL sp_…` mit Ausgabefenster, Support-Anfragen beantworten |
| `agb.html`, `datenschutz.html` | AGB und Datenschutzerklärung (Mustertexte, keine Rechtsberatung) |
| `css/style.css` | Farben (oben unter `:root`), Schriften, Abstände, Formulare, Smartphone-Ansicht |
| `js/script.js` | Produkte laden und anzeigen, Filter, Ernährungsplan und "Meine Pläne", Warenkorb, Login-Ablauf, Bestellen, Support (FAQ, Formular, "Anfragen") |
| `assets/logo.png` | Shop-Logo im Original (1254 px, nur als Vorlage, wird nicht geladen) |
| `assets/logo-96.png`, `logo-192.png`, `logo-480.webp/.png` | Verkleinerte Logos: Browser-Symbol, Kopf/Fuss, Logo für Suchmaschinen |
| `assets/hero-foto-420/840.webp/.jpg` | Foto im Startbereich (Unsplash, Ayla Verschueren; Lizenz in `LIZENZEN.md`), zwei Grössen für normale und scharfe Bildschirme |
| `assets/og-bild.jpg` | Vorschaubild beim Teilen des Links (1200 × 630) |
| `404.html` | Seite „nicht gefunden“ mit Links zurück in den Shop (eigene Gestaltung, Pfade mit `/`) |
| `wartung.html` | Wartungsseite: „Wir sind gleich wieder für dich da“ (Status 503) |
| `wartung.aus` / `wartung.an` | Schalter Wartungsmodus: Liegt `wartung.an` im Website-Ordner, sehen Kunden die Wartungsseite |
| `robots.txt`, `sitemap.xml` | Suchmaschinen: was gelesen werden darf, Liste der öffentlichen Seiten |
| `api/wartung.php` | Antwort aller Shop-Schnittstellen während der Wartung (JSON, Status 503) |
| `api/admin/wartung.php` | Nur für Admins: Wartungsmodus anzeigen (GET), ein- und ausschalten (POST mit CSRF-Token) |
| `api/shop/products.php` | Liefert alle Produkte aus der Datenbank (ohne Login) |
| `api/konto/register.php` | Registrierung: Eingaben prüfen, Passwort hashen, User + Warenkorb anlegen |
| `api/konto/login.php` | Login: Passwort prüfen, Session starten, Eintrag in `login_log` |
| `api/konto/logout.php` | Session beenden |
| `api/konto/passwort.php` | Passwort vergessen: Einmal-Link per E-Mail anfordern (`anfordern`) und neues Passwort setzen (`setzen`) |
| `api/konto/session.php` | Gibt zurück, ob und wer eingeloggt ist (beim Laden der Seite) |
| `api/shop/cart.php` | Warenkorb laden, Produkt hinzufügen, Menge ändern oder setzen, entfernen, leeren, Gast-Warenkorb übernehmen |
| `api/shop/order.php` | Bestellung prüfen und speichern (Gast oder eingeloggt), Newsletter-Anmeldung |
| `api/shop/orders.php` | Bestellungen des eingeloggten Users |
| `api/ernaehrungsplan/diet_plan.php` | Liste der Krankheiten/Kategorien; Ernährungsplan für eine oder mehrere Krankheiten + Tier mit passenden Produkt-IDs und Hinweisen zu Kombinationen (ohne Login) |
| `api/ernaehrungsplan/saved_plans.php` | "Meine Pläne": Pläne des eingeloggten Kunden laden, speichern (`save`), löschen (`delete`) |
| `api/support/faq.php` | Häufige Fragen (nur sichtbare, ohne Login) |
| `api/support/tickets.php` | Support-Anfrage stellen (`create`, auch als Gast), "Anfragen" laden (GET) und beantworten (`reply`), beides nur eingeloggt und nur eigene |
| `api/admin/support.php` | Nur für Admins: Liste der Anfragen, Verlauf einer Anfrage (GET), antworten (`reply`) und Status setzen (`status`) per POST mit CSRF-Token |
| `api/admin/admin_login.php` | Admin-Login für die Datenbankverwaltung: prüft Passwort und Rolle `admin`, setzt den Admin-Zugang in der Session; `logout` beendet ihn |
| `api/admin/admin_db.php` | Nur für Admins: Tabellen und Zeilen lesen (GET), Zeilen, Tabellen und Spalten ändern (POST mit CSRF-Token) |
| `api/admin/sql_editor.php` | Nur für Admins: Liste der Prozeduren `sp_…` (GET), genau einen `CALL`-Befehl ausführen und alle Ergebnisse zurückgeben (POST mit CSRF-Token) |
| `includes/config.php` | PDO-Verbindung, Session-Einstellungen, gemeinsame Hilfsfunktionen (auch die Prüfungen für Name, E-Mail und Passwort, die Registrierung, Bestellung, Support und SQL-Editor teilen; `require_session_if_account()`) |
| `includes/anmelde_bremse.php` | Schutz vor Passwort-Raten (Zähler pro Konto und IP, 15 Minuten; jeder Versuch zählt vor der Passwort-Prüfung, auch bei gleichzeitigen Anfragen) |
| `includes/mail.php` | E-Mail senden (nur „Passwort vergessen“; Absender `MAIL_FROM` in `config.local.php`) |
| `includes/datenschutz.php` | Löschfristen: Login-Protokoll nach 6 Monaten, Support-IP nach 1 Tag (`privacy_cleanup()`) |
| `includes/wartung_vorschau.php` | Vorschau-Schlüssel für Admins während der Wartung (an die Admin-Sitzung gebunden, beim Abmelden entzogen) |
| `includes/support.php` | Gemeinsame Regeln für den Support: Kategorien, Status, Grenzen, Nachricht speichern, verständliche Meldung, wenn Tabellen/Prozeduren fehlen |
| `includes/config.local.example.php` | Vorlage für die Datenbank-Zugangsdaten |
| `includes/config.local.php` | Eigene Zugangsdaten (nicht in Git, aus der Vorlage erstellen) |
| `.htaccess` | Sperrt `.git`, `.gitignore`, `.md`-Dateien und die VS-Code-Datei; freundliche Fehlerseiten (403/404 → `404.html`, 500/502/503 → `wartung.html`); Wartungsmodus; Browser-Cache 30 Tage für Bilder/CSS/JS; Komprimierung |
| `includes/.htaccess`, `database/.htaccess` | Sperren den jeweiligen Ordner für den Browser |
| `database/schema.sql` | Datenbank, alle Tabellen und Produkte (Neuinstallation) |
| `database/update_orders.sql` | Nur die Bestell- und Newsletter-Tabellen (für eine bestehende Datenbank) |
| `database/update_ernaehrungsplan.sql` | Nur die Ernährungsplan-Tabellen, gespeicherte Pläne und Diät-Produkte (für eine bestehende Datenbank) |
| `database/update_admin.sql` | Nur die Spalte `users.role` für die Admin-Rolle (für eine bestehende Datenbank) |
| `database/update_support.sql` | Nur die Support-Tabellen `support_tickets`, `support_messages`, `faq` und die Beispiel-FAQ (für eine bestehende Datenbank) |
| `database/update_support_ungelesen.sql` | Nur die Spalte `support_tickets.customer_unread` für die Zahl bei neuen Support-Antworten (für eine bestehende Datenbank) |
| `database/update_utf8mb4.sql` | Stellt alle Tabellen auf `utf8mb4` um und trägt die Symbole der Krankheiten neu ein (wenn sie als `?` erscheinen) |
| `database/update_login_log_index.sql` | Bestehende Datenbank bekommt den Index `idx_login_log_at` auf `login_log.login_at` (Löschfrist bei jedem Login/Besuch schnell). Zweimal einspielen schadet nicht, MySQL 8 und MariaDB. |
| `database/procedures.sql` | 45 Stored Procedures (Produkte, Registrieren, Login, Warenkorb, Bestellen auch als Gast, Meine Bestellungen, Ernährungsplan, Meine Pläne, Umsatz pro Produkt, Rolle ändern, Support); die Website ruft sie bei alwaysdata auf (`DB_PROCEDURES = true`), in Workbench zum Ausprobieren |
| `.gitignore` | Dateien, die nicht in Git gespeichert werden (z. B. `config.local.php`) |
| `Tierfutter-Shop.code-workspace` | VS-Code-Arbeitsbereich (Einrückung 2 Leerzeichen) |

Alle PHP-Dateien in `api/` antworten mit JSON und werden von `js/script.js`
über die Funktion `api()` per `fetch` aufgerufen (z. B. `api('shop/cart.php')`).
Sie sind nach Thema in Unterordner sortiert: `konto/`, `shop/`,
`ernaehrungsplan/` und `admin/`. Jede Datei bindet zuerst
`includes/config.php` ein (`require __DIR__ . '/../../includes/config.php'`). Es gibt keine eigenen
PHP-Seiten, die Seite bleibt `index.html`.

---

## Datenmodell

### ER-Diagramm

GitHub zeichnet dieses Diagramm automatisch. In VS Code braucht die
Markdown-Vorschau dafür die Erweiterung *Markdown Preview Mermaid Support*.

Lesehilfe für die Linien: `||` = genau 1, `|o` = 0 oder 1, `o{` = 0 bis viele,
`|{` = 1 bis viele. `newsletter` hat keine Verbindung, weil sich auch Gäste
ohne Konto anmelden können. `faq` steht ebenfalls für sich.

```mermaid
erDiagram
  users ||--o{ login_log : "meldet sich an"
  users ||--o{ password_resets : "fordert Link an"
  users ||--|| carts : "besitzt"
  carts ||--o{ cart_items : "enthält"
  products ||--o{ cart_items : "liegt in"
  users |o--o{ orders : "bestellt"
  orders ||--|{ order_items : "enthält"
  products ||--o{ order_items : "wird bestellt in"
  conditions ||--|{ plan_steps : "besteht aus"
  conditions ||--o{ product_conditions : "empfiehlt"
  products ||--o{ product_conditions : "passt zu"
  conditions ||--o{ combination_notes : "Hinweis zu Kombination"
  users ||--o{ saved_plans : "speichert"
  saved_plans ||--|{ saved_plan_conditions : "enthält"
  conditions ||--o{ saved_plan_conditions : "ist gewählt in"
  users |o--o{ support_tickets : "fragt an"
  orders |o--o{ support_tickets : "betrifft"
  support_tickets ||--|{ support_messages : "enthält"
  users |o--o{ support_messages : "schreibt"

  users {
    int user_id PK
    varchar name
    varchar email UK
    varchar password_hash
    enum role
    datetime registered_at
  }
  login_log {
    int log_id PK
    int user_id FK
    datetime login_at
    varchar ip_address
  }
  password_resets {
    int reset_id PK
    int user_id FK
    char token_hash "SHA-256, UNIQUE"
    datetime expires_at
    datetime created_at
  }
  products {
    int product_id PK
    varchar name
    varchar description
    decimal price
    varchar image_path
    varchar animal
    varchar food_type
    varchar special
    varchar taste
    varchar size
    varchar tag
    char color
    char tint
    decimal age_min
    decimal age_max
    decimal weight_min
    decimal weight_max
  }
  carts {
    int cart_id PK
    int user_id FK, UK "1 Warenkorb pro User"
    datetime created_at
  }
  cart_items {
    int cart_id PK, FK
    int product_id PK, FK
    int quantity "1 bis 99"
  }
  orders {
    int order_id PK
    int user_id FK "NULL bei Gästen"
    datetime ordered_at
    varchar first_name
    varchar last_name
    varchar email
    varchar phone
    varchar street
    char zip
    varchar city
    varchar payment_method
    decimal total
    datetime terms_accepted_at
    datetime privacy_accepted_at
  }
  order_items {
    int order_id PK, FK
    int product_id PK, FK
    varchar product_name "Name beim Bestellen"
    decimal unit_price "Preis beim Bestellen"
    int quantity "1 bis 99"
  }
  newsletter {
    int newsletter_id PK
    varchar email UK
    datetime subscribed_at
  }
  conditions {
    int condition_id PK
    varchar name UK
    varchar icon
    varchar goal
    int sort_order
  }
  plan_steps {
    int step_id PK
    int condition_id FK
    varchar animal "NULL = Hund und Katze"
    varchar label
    varchar text
    int sort_order
  }
  product_conditions {
    int product_id PK, FK
    int condition_id PK, FK
  }
  combination_notes {
    int condition_a PK, FK "kleinere ID"
    int condition_b PK, FK
    varchar note
  }
  saved_plans {
    int plan_id PK
    int user_id FK
    varchar animal
    varchar pet_name
    datetime created_at
  }
  saved_plan_conditions {
    int plan_id PK, FK
    int condition_id PK, FK
  }
  support_tickets {
    int ticket_id PK
    int user_id FK "NULL bei Gästen"
    int order_id FK "optional"
    varchar name
    varchar email
    varchar category
    varchar subject
    varchar status "offen, in Bearbeitung, erledigt"
    tinyint customer_unread "neue Antwort ungelesen"
    varchar ip_address "Spamschutz"
    datetime created_at
    datetime updated_at
  }
  support_messages {
    int message_id PK
    int ticket_id FK
    varchar sender "kunde oder support"
    int author_id FK
    text message
    datetime created_at
  }
  faq {
    int faq_id PK
    varchar question
    text answer
    int sort_order
    tinyint visible
  }
```

### Tabellen

| Tabelle | Zweck |
|---|---|
| `users` | `user_id`, `name`, `email` (UNIQUE), `password_hash`, `role` (`kunde` oder `admin`, Standard `kunde`), `registered_at` |
| `login_log` | Erfolgreiche Logins: `user_id`, `login_at`, `ip_address` (Einträge älter als 6 Monate löscht der Shop automatisch) |
| `password_resets` | Einmal-Links von „Passwort vergessen“: `user_id`, `token_hash` (nur SHA-256 des Schlüssels), `expires_at` (60 Minuten); nach Gebrauch und nach Ablauf gelöscht |
| `products` | `product_id`, `name`, `description`, `price`, `image_path` sowie Filter- und Anzeigedaten: `animal`, `food_type`, `special`, `taste`, `size`, `tag`, `color`, `tint`, `age_min`, `age_max`, `weight_min`, `weight_max` |
| `carts` | Ein Warenkorb pro User: `cart_id`, `user_id` (UNIQUE), `created_at` |
| `cart_items` | Positionen: PK (`cart_id`, `product_id`), `quantity` (1 bis 99) |
| `orders` | Bestellung: `order_id`, `user_id` (leer bei Gästen), `ordered_at`, Kontakt (`first_name`, `last_name`, `email`, `phone`), Adresse (`street`, `zip`, `city`), `payment_method`, `total`, `terms_accepted_at`, `privacy_accepted_at` |
| `order_items` | Positionen: PK (`order_id`, `product_id`), `product_name`, `unit_price`, `quantity` |
| `newsletter` | Anmeldungen: `newsletter_id`, `email` (UNIQUE), `subscribed_at` |
| `conditions` | Krankheit/Kategorie für den Ernährungsplan: `condition_id`, `name` (UNIQUE), `icon` (Symbol auf der Kachel), `goal` (Ziel), `sort_order` |
| `plan_steps` | Zeilen eines Plans: `condition_id`, `animal` (leer = Hund und Katze, sonst nur dieses Tier), `label` (Futter, Tagesablauf, Leckerlis, Vermeiden, Kontrolle, Wichtig), `text`, `sort_order` |
| `product_conditions` | Welche Produkte zu welcher Kategorie passen: PK (`product_id`, `condition_id`) |
| `combination_notes` | Hinweis, wenn zwei Krankheiten zusammen gewählt werden: PK (`condition_a`, `condition_b`, kleinere ID zuerst), `note` |
| `saved_plans` | Gespeicherte Pläne der Kunden: `plan_id`, `user_id`, `animal`, `pet_name` (freiwillig), `created_at`. Nur die Auswahl wird gespeichert, der Inhalt kommt immer aktuell aus `plan_steps`. |
| `saved_plan_conditions` | Krankheiten eines gespeicherten Plans: PK (`plan_id`, `condition_id`) |
| `support_tickets` | Support-Anfrage: `ticket_id`, `user_id` (leer bei Gästen), `order_id` (optional, betroffene Bestellung), `name`, `email`, `category` (Bestellung, Produkt, Ernährungsplan, Konto, Sonstiges), `subject`, `status` (offen, in Bearbeitung, erledigt), `customer_unread` (1 = Support hat geantwortet, Kunde hat es noch nicht gesehen), `ip_address` (nur Spamschutz), `created_at`, `updated_at` |
| `support_messages` | Nachrichten einer Anfrage: `message_id`, `ticket_id`, `sender` (`kunde` oder `support`), `author_id` (wer geschrieben hat), `message`, `created_at` |
| `faq` | Häufige Fragen im Support-Bereich: `faq_id`, `question`, `answer`, `sort_order`, `visible` (0 = ausgeblendet) |

Kardinalitäten:
- `users` → `login_log`: **1 : N**
- `users` → `password_resets`: **1 : N**
- `users` → `carts`: **1 : 1** (UNIQUE auf `carts.user_id`)
- `carts` ↔ `products`: **N : M**, aufgelöst über `cart_items`
- `users` → `orders`: **1 : N**, optional (Gastbestellungen haben keinen User)
- `orders` ↔ `products`: **N : M**, aufgelöst über `order_items`
- `conditions` → `plan_steps`: **1 : N**
- `conditions` ↔ `products`: **N : M**, aufgelöst über `product_conditions`
- `conditions` ↔ `conditions`: **N : M**, Hinweise zu Kombinationen über `combination_notes`
- `users` → `saved_plans`: **1 : N**
- `saved_plans` ↔ `conditions`: **N : M**, aufgelöst über `saved_plan_conditions` (ein Tier kann mehrere Krankheiten haben)
- `users` → `support_tickets`: **1 : N**, optional (Anfragen von Gästen haben keinen User)
- `orders` → `support_tickets`: **1 : N**, optional (eine Anfrage kann eine Bestellung betreffen)
- `support_tickets` → `support_messages`: **1 : N** (der Verlauf einer Anfrage)

### Löschregeln

**Die Regeln gelten automatisch.** Man muss nichts konfigurieren. Sie stehen
als `ON DELETE …` direkt in den Fremdschlüsseln der Tabellen (`schema.sql`,
`update_orders.sql`, `update_ernaehrungsplan.sql`, `update_support.sql`). Sobald die Datei importiert ist, setzt die Datenbank sie bei
jedem Löschen selbst durch, egal ob in phpMyAdmin, MySQL Workbench, in der
Datenbankverwaltung der Website oder per SQL-Befehl.

**Sie reagieren nur, wenn jemand etwas löscht.** Von selbst wird nie etwas
gelöscht, und auch die Website löscht weder Benutzer noch Produkte.

| Fremdschlüssel | Regel | Bedeutung |
|---|---|---|
| `login_log.user_id`, `carts.user_id`, `password_resets.user_id` | `CASCADE` | User gelöscht → Login-Protokoll, Warenkorb und offene Passwort-Links werden mitgelöscht |
| `cart_items.cart_id`, `cart_items.product_id` | `CASCADE` | Warenkorb oder Produkt gelöscht → Positionen im Warenkorb werden mitgelöscht |
| `order_items.order_id` | `CASCADE` | Bestellung gelöscht → ihre Positionen werden mitgelöscht |
| `plan_steps.condition_id` | `CASCADE` | Kategorie gelöscht → ihre Plan-Schritte werden mitgelöscht |
| `product_conditions.product_id`, `product_conditions.condition_id` | `CASCADE` | Produkt oder Kategorie gelöscht → nur die Zuordnung verschwindet |
| `saved_plans.user_id` | `CASCADE` | User gelöscht → seine gespeicherten Pläne werden mitgelöscht |
| `saved_plan_conditions.plan_id`, `saved_plan_conditions.condition_id` | `CASCADE` | Plan gelöscht → seine Krankheiten-Zuordnung wird mitgelöscht; Kategorie gelöscht → sie verschwindet aus den Plänen |
| `combination_notes.condition_a`, `combination_notes.condition_b` | `CASCADE` | Kategorie gelöscht → ihre Hinweise zu Kombinationen werden mitgelöscht |
| `orders.user_id` | `SET NULL` | User gelöscht → seine Bestellungen **bleiben**, nur `user_id` wird leer (Aufbewahrungspflicht für Geschäftsunterlagen) |
| `support_messages.ticket_id` | `CASCADE` | Anfrage gelöscht → ihre Nachrichten werden mitgelöscht |
| `support_tickets.user_id`, `support_tickets.order_id`, `support_messages.author_id` | `SET NULL` | User oder Bestellung gelöscht → die Anfrage und ihr Verlauf **bleiben**, nur die Verknüpfung wird leer (Name und E-Mail stehen in der Anfrage selbst) |
| `order_items.product_id` | `RESTRICT` | Ein Produkt, das schon bestellt wurde, **kann nicht gelöscht werden**. Die Datenbank lehnt das Löschen mit einer Fehlermeldung ab. |

Beispiele:

| Du löschst … | Was automatisch passiert |
|---|---|
| einen Benutzer | Warenkorb und Login-Protokoll werden mitgelöscht. Seine Bestellungen und Support-Anfragen bleiben, nur `user_id` wird leer. |
| eine Support-Anfrage | Ihre Nachrichten in `support_messages` werden mitgelöscht. |
| eine Bestellung | Ihre Positionen in `order_items` werden mitgelöscht. |
| ein Produkt, das schon bestellt wurde | Die Datenbank verweigert das Löschen (Fehler #1451). |
| ein Produkt, das nie bestellt wurde | Es wird gelöscht, auch aus allen Warenkörben. |

Die Regeln ansehen: in phpMyAdmin eine Tabelle öffnen (z. B. `order_items`)
→ *Struktur* → *Beziehungsansicht*, oder in Workbench die Tabelle mit
*Alter Table* → Reiter *Foreign Keys* öffnen.

Ausserdem speichert `order_items` Name und Preis zum Bestellzeitpunkt. Ändert
sich später der Produktpreis, bleibt die alte Bestellung korrekt.

### SQL-Dateien

| Datei | Wofür | Behalten? |
|---|---|---|
| `database/schema.sql` | Datenbank **komplett neu** aufsetzen (anderer PC, Lehrperson, alles zurücksetzen). Enthält alle 18 Tabellen, die Produkte, die Ernährungspläne und die Beispiel-FAQ. **Löscht vorhandene Daten.** | **Ja, unbedingt.** Ohne sie lässt sich die Datenbank nicht neu aufbauen. |
| `database/update_orders.sql` | Eine **bestehende** Datenbank um `orders`, `order_items` und `newsletter` ergänzen. Andere Daten bleiben erhalten. Zweimal importieren schadet nicht. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
| `database/update_ernaehrungsplan.sql` | Eine **bestehende** Datenbank um `conditions`, `plan_steps`, `product_conditions`, `combination_notes`, `saved_plans`, `saved_plan_conditions` und die Diät-Produkte 9 bis 22 ergänzen. Andere Daten bleiben erhalten. Zweimal importieren schadet nicht. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
| `database/update_support.sql` | Eine **bestehende** Datenbank um `support_tickets`, `support_messages` und `faq` (mit 8 Beispiel-Fragen) ergänzen. Andere Daten bleiben erhalten, geänderte FAQ-Texte werden nicht überschrieben. Zweimal importieren schadet nicht. Danach `procedures.sql` neu importieren. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
| `database/update_support_ungelesen.sql` | Eine **bestehende** Datenbank mit Support-Tabellen um die Spalte `support_tickets.customer_unread` ergänzen (Zahl bei neuen Antworten). Andere Daten bleiben erhalten. Zweimal importieren schadet nicht, läuft mit MariaDB und MySQL 8. Danach `procedures.sql` neu importieren. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
| `database/update_utf8mb4.sql` | Tabellen einer **bestehenden** Datenbank auf `utf8mb4` umstellen und die Symbole der Krankheiten reparieren (wenn sie als `?` erscheinen). Daten bleiben erhalten. Zweimal ausführen schadet nicht. | Nur nötig, wenn die Symbole fehlen. |
| `database/update_admin.sql` | Eine **bestehende** Datenbank um die Spalte `users.role` ergänzen (Admin-Rolle). Andere Daten bleiben erhalten. Zweimal importieren schadet nicht. Läuft mit MariaDB und MySQL 8 (prüft die Spalte über `information_schema`, weil MySQL `ADD COLUMN IF NOT EXISTS` nicht kennt). | Nur einmal pro Datenbank nötig, darf aber bleiben. |

Frühere Versionen der Dateien speichert Git, auf GitHub unter *History*.

---

## Ablauf

**Seite laden:** `script.js` holt alle Produkte von `products.php` und
zeigt sie an. Danach fragt es `session.php`, ob noch jemand eingeloggt ist.

**Gast (nicht eingeloggt):** Der Warenkorb wird im Browser gespeichert
(`localStorage`, Schlüssel `tierfutter-cart`).

**Registrierung:** `register.php` legt den User und seinen Warenkorb in
einer Transaktion an und loggt ihn direkt ein.

**Login:** `login.php` prüft das Passwort mit `password_verify`, erneuert
die Session-ID und schreibt einen Eintrag in `login_log`. Danach schickt
`script.js` den Gast-Warenkorb an `cart.php` (Aktion `merge`). Die Mengen
werden zum gespeicherten Warenkorb addiert und der Gast-Warenkorb im
Browser wird gelöscht.

**Eingeloggt:** Jede Warenkorb-Änderung geht an `cart.php`. Die Antwort ist
immer der aktuelle Warenkorb aus der Datenbank.

**Im Warenkorb-Fenster:** Die Menge lässt sich mit − / + ändern oder direkt
eintippen (Enter oder Feld verlassen): 0 entfernt das Produkt, mehr als 99
wird auf 99 begrenzt, bei Unsinn (leer, Komma) bleibt die alte Menge mit
Hinweis. "Warenkorb leeren" fragt im Fenster selbst nach ("Ja, leeren" /
"Abbrechen"). "Neu laden" (nur mit Konto) holt den Warenkorb nochmals vom
Server, z. B. wenn er direkt nach dem Anmelden nicht geladen werden konnte
(Datenbank kurz weg, Wartung beginnt genau dann): Die Anmeldung bleibt, der
Warenkorb sagt "konnte nicht geladen werden" statt "leer", Bestellen geht
erst danach wieder; ein Gast-Warenkorb wird beim Neuladen nachträglich
übernommen.

**Logout:** `logout.php` beendet die Session. Der Warenkorb bleibt in der
Datenbank und ist beim nächsten Login wieder da.

**Bestellen:** Im Warenkorb auf "Jetzt bestellen". Das Formular fragt
Kontakt, Lieferadresse und Zahlungsart ab. AGB und Datenschutz müssen
angehakt sein, der Newsletter ist freiwillig und nicht vorausgewählt.
Bei eingeloggten Usern sind Name und E-Mail vorausgefüllt.
`order.php` prüft alle Eingaben noch einmal und speichert in einer
Transaktion: Bestellung, Positionen, Warenkorb leeren, Newsletter. Geht ein
Schritt schief, wird nichts gespeichert.
- Eingeloggt: Die Positionen kommen aus dem Warenkorb in der Datenbank.
  Der Warenkorb wird dabei gesperrt (`FOR UPDATE`), damit kein Produkt
  verloren geht, das gleichzeitig in einem anderen Tab hinzugefügt wird.
- Gast: Der Browser schickt nur Produkt-IDs und Mengen. Preise und Namen
  holt der Server immer aus der Datenbank, nie aus der Anfrage.

**Ernährungsplan:** Der Bereich steht direkt unter dem Hero-Bereich (Knopf
"Ernährungsplan erstellen" und Menüpunkt "Ernährungsplan"). Der Kunde wählt in
drei Schritten per Kachel das Tier und eine oder mehrere Krankheiten,
optional den Namen des Tiers. Bei mehreren Krankheiten zeigt der Plan zuerst
einen Hinweis, dass sich die Pläne widersprechen können, und die passenden
Einträge aus `combination_notes` (z. B. Niere + Diabetes). Danach folgt pro
Krankheit ein eigener Abschnitt mit Ziel und Plan. Die empfohlenen Produkte
stehen für alle gewählten Krankheiten zusammen in einem Bereich, jedes
Produkt nur einmal, mit dem Vermerk "Passt zu: …". `diet_plan.php` liefert Ziel,
die Plan-Schritte für dieses Tier und die IDs der passenden Produkte.
`script.js` zeigt den Plan und die Produktkarten (mit Warenkorb-Knopf) an.
"Drucken" druckt nur den Plan. Mit "Plan speichern" legen eingeloggte Kunden
den Plan in ihrem Konto ab (`saved_plans.php`), Gäste werden zuerst zum Login
geführt. Im Konto-Menü öffnet "Meine Ernährungspläne" die gespeicherten Pläne zum Anzeigen
oder Löschen. Der Hinweis, dass der Plan keine
tierärztliche Beratung ersetzt und man die Tierarztpraxis kontaktieren soll,
steht immer sichtbar über dem Formular und unter jedem Plan.

**Gestaltung (27.12.2026, „ruhig & hochwertig“):** weisser Grund, Tannengrün als
einzige Akzentfarbe, feine Linien statt Kästen und Schatten. Schriften lokal in
`assets/fonts/`: Inter für Text und Bedienung, Source Serif 4 nur für die grossen
Überschriften (Lizenzen in `LIZENZEN.md`). Bewusst weggelassen, weil es nach
Vorlage aussieht: Grossbuchstaben-Etiketten, Mittelpunkte als Trenner, Pillen-Schilder,
Emojis, Sprechblasen. Kopf in einer Zeile (auf schmalen Bildschirmen Navigation in einer
zweiten Zeile, auf niedrigen Querformaten als Wischleiste), Startbereich mit
Überschrift, einem Knopf und dem Foto, darunter drei Textspalten "Für Hunde", "Für
Katzen", "Diätfutter" mit Anzahl (Klick setzt den Filter). Das Sortiment ist ein
"Regal" mit feinen Fugen: Die gezeichnete Packung dient als Platzhalter für
Produktfotos und hüpft beim Überfahren mit der Maus. Fusszeile in Spalten. Die
Stil-Datei `css/style.css` ist nach Abschnitten geordnet (Übersicht im Kopf der Datei).

**Kopfbereich:** Gäste sehen "Registrieren", "Anmelden" und den Warenkorb
(auf dem Handy nur "Anmelden"; im Dialog wechselt "Noch kein Konto?
Registrieren" zur Registrierung). Eingeloggt erscheint stattdessen ein
Konto-Knopf mit den Anfangsbuchstaben und dem Vornamen. Er öffnet ein Menü mit
"Meine Bestellungen", "Meine Ernährungspläne", "Meine Support-Anfragen",
"Admin-Bereich" (nur für Admins) und "Abmelden". Das Menü schliesst mit
Escape, mit einem Klick daneben oder nach der Auswahl; die Pfeiltasten
wandern durch die Einträge. Der Warenkorb zeigt die Anzahl Artikel als Zahl.
Der Link "Admin" steht für alle unten auf der Seite.

**Meine Bestellungen:** Im Konto-Menü zeigt "Meine Bestellungen" alle
früheren Bestellungen (`orders.php`).

**Support:** Der Menüpunkt "Support" (und "Schreib uns" unten auf der Seite)
führt zum Support-Bereich. Links stehen die häufigen Fragen aus der Tabelle
`faq` (`api/support/faq.php`, zum Aufklappen), rechts das Formular "Anfrage
stellen" mit Kategorie, Betreff und Nachricht.
- Gast: Name und E-Mail sind Pflicht. Die Antwort kommt per E-Mail (ein
  Admin schreibt sie über den E-Mail-Link in der Support-Ansicht).
- Eingeloggt: Name und E-Mail kommen aus dem Konto (der Server nimmt sie aus
  der Session, nicht aus der Anfrage). Optional wählt man eine eigene
  Bestellung aus. Im Konto-Menü öffnet "Meine Support-Anfragen" alle eigenen
  Anfragen mit Status und Verlauf; darunter kann man weiterschreiben.
- Neue Antwort: Antwortet der Support, setzt er `customer_unread = 1`. Der
  Kunde sieht dann einen orangen Punkt am Konto-Knopf und die Anzahl bei
  "Meine Support-Anfragen" (`GET tickets.php?unread=1`, beim Laden der Seite
  und wenn man zum Tab zurückkehrt). Die Anfrage ist mit "Neue Antwort"
  markiert und aufgeklappt. Beim Öffnen gilt alles als gelesen
  (`POST {"action":"read"}`); schreibt der Kunde selbst, ebenfalls. Es werden
  keine E-Mails verschickt. Fehlt die Spalte (Update nicht importiert), bleibt
  die Zahl einfach weg.
- `api/support/tickets.php` speichert Anfrage und erste Nachricht in einer
  Transaktion. Schutz gegen Spam: ein für Menschen unsichtbares Feld
  (`website`) muss leer sein, und es sind höchstens 5 neue Anfragen pro Stunde
  möglich: angemeldet pro Konto, bei Gästen pro IP-Adresse (nur Gast-Anfragen
  zählen). So sperrt sich eine Schulklasse am gleichen Anschluss nicht aus. Gegen viele
  Wegwerf-Konten senden alle Konten eines Anschlusses zusammen höchstens 50 neue
  Anfragen und 200 Antworten in 15 Minuten. "Meine Support-Anfragen" lädt höchstens 1000
  Nachrichten (Schutz vor Absturz). Die
  IP-Adresse wird nur bei Gästen gespeichert.
- Admins öffnen in `admin.html` den Knopf "Support-Anfragen" (die Zahl zeigt die
  offenen Anfragen). Die Liste zeigt offene Anfragen zuerst; ein roter Punkt
  heisst "letzte Nachricht vom Kunden". Ein Klick zeigt den Verlauf, darunter
  "Antwort senden" und "Status speichern".
- **Löschen:** In der Admin-Ansicht steht unter einer geöffneten Anfrage
  *Anfrage löschen* (mit Rückfrage). Gelöscht werden die Anfrage und alle
  Nachrichten (`support_messages` folgt per `ON DELETE CASCADE`), z. B. wenn ein
  Kunde die Löschung seiner Daten verlangt.
- **Automatisch aufräumen (Datenschutz):** Erledigte Anfragen, die seit
  12 Monaten nicht mehr geändert wurden, werden gelöscht
  (`SUPPORT_AUFBEWAHRUNG_MONATE` in `includes/support.php`,
  `sp_support_aufraeumen`). Das passiert ohne Zeitplan nebenbei, wenn ein Admin
  die Liste öffnet oder jemand eine neue Anfrage stellt. Klappt das Aufräumen
  nicht (z. B. Prozedur fehlt), läuft alles andere normal weiter.
- **IP-Adressen nur so lange wie nötig:** Die IP einer Anfrage braucht es nur für
  die Spam-Grenze (5 pro Stunde); nach 1 Tag wird sie geleert
  (`SUPPORT_IP_AUFBEWAHRUNG_TAGE`, `sp_support_ip_leeren`). Login-Einträge
  (`login_log`) werden nach 6 Monaten gelöscht (`LOGIN_LOG_AUFBEWAHRUNG_MONATE`,
  `sp_login_log_aufraeumen`). Beides macht `privacy_cleanup()` in
  `includes/datenschutz.php` bei jedem Login, bei neuen Support-Anfragen, in der
  Admin-Liste und einmal pro Besuch (auch wenn nur Gäste einkaufen); dabei werden
  auch abgelaufene Zähler der Anmelde-Bremse gelöscht. Fehler landen nur im Log.
- Der Status wechselt auch von selbst: Antwortet der Support auf eine offene
  Anfrage, wird sie "in Bearbeitung". Schreibt der Kunde zu einer erledigten
  Anfrage, wird sie wieder "offen".
- Fallen die Support-Tabellen oder -Prozeduren aus (z. B. noch nicht
  importiert), zeigt die Seite einen Hinweis mit der E-Mail-Adresse statt
  eines Fehlers; der Admin-Bereich nennt die fehlenden Dateien.

### Warenkorb-API (`api/shop/cart.php`)

| Anfrage | Wirkung |
|---|---|
| `GET api/shop/cart.php` | Warenkorb laden |
| `POST {"action":"add","product_id":1,"quantity":1}` | Hinzufügen (`quantity` optional) |
| `POST {"action":"change","product_id":1,"delta":-1}` | Menge ändern, bei 0 entfernen |
| `POST {"action":"set","product_id":1,"quantity":12}` | Menge setzen (1–99, nur für Produkte im Warenkorb) |
| `POST {"action":"remove","product_id":1}` | Entfernen |
| `POST {"action":"clear"}` | Warenkorb leeren |
| `POST {"action":"merge","items":{"1":2,"3":1}}` | Gast-Warenkorb übernehmen |

Antwort: `{"items": {"1": 2, "3": 1}}` (Produkt-ID → Menge) oder
`{"error": "..."}` mit HTTP-Fehlercode (z. B. 401, wenn nicht eingeloggt).

---

## Suchmaschinen (SEO) und Tempo

- Seitentitel und Beschreibung nennen, was der Shop anbietet (Tierfutter für
  Hund und Katze, Bargen SH); jede öffentliche Seite hat `canonical`.
- `lang="de-CH"`, eine `h1` pro Seite, darunter `h2`/`h3` in richtiger Reihenfolge.
- Strukturierte Daten (schema.org): `PetStore` im Kopf von `index.html`,
  die Produkte als `ItemList` mit Preis in CHF ergänzt `script.js` nach dem Laden.
- Vorschau beim Teilen (Open Graph) mit `assets/og-bild.jpg`.
- `robots.txt` sperrt `admin.html` und `api/`, `sitemap.xml` listet die
  öffentlichen Seiten; `admin.html`, `404.html`, `wartung.html` haben `noindex`.
- Während der Wartung antwortet der Server mit 503 und `Retry-After`, damit
  Suchmaschinen die Seite nicht als kaputt merken.
- Tempo: Logo als kleine PNG/WebP-Dateien statt 760 KB, Bilder mit Breite/Höhe
  (kein Springen beim Laden), Bilder/CSS/JS 30 Tage im Browser-Cache
  (darum nach CSS/JS-Änderungen `?v=N` erhöhen), Texte komprimiert.
- Bedienung: „Zum Inhalt springen“ für Tastatur, sichtbarer Fokusrahmen,
  Knöpfe mindestens 40 px hoch, weniger Bewegung bei „Bewegung reduzieren“.
- Kompakt: wenig Leerraum; auf dem Handy Navigation als eine Zeile zum Wischen,
  Startbereich ohne grosses Bild (das Logo steht im Kopf).
- Animationen: Bereiche und Produktkarten blenden beim Scrollen ein
  (`reveal()` mit IntersectionObserver, nur was ins Bild kommt), Karten heben
  sich beim Überfahren an, der Warenkorb hüpft beim Hinzufügen, Menü, Dialoge,
  Meldungen und FAQ-Antworten gleiten auf. Nur `opacity`/`transform` (flüssig).
  SEO bleibt sicher: Ohne JavaScript, beim Drucken und bei „Bewegung
  reduzieren“ ist alles sofort sichtbar; der Startbereich wird nicht animiert,
  damit er sofort steht (Ladezeit-Wertung bei Google).

## Sicherheit

- **Passwort vergessen:** Link per E-Mail mit 64 zufälligen Zeichen, in der Datenbank nur als
  SHA-256 (`password_resets`), 60 Minuten gültig, nur einmal nutzbar. Die Antwort verrät nicht,
  ob es ein Konto gibt; höchstens 3 Links pro Konto und Stunde, 20 pro IP in 15 Minuten. Der Link
  zeigt immer auf die eingestellte Shop-Adresse (`SITE_URL`), nie auf die Adresse aus der Anfrage,
  und die E-Mail enthält keinen Kontonamen (kein fremder Text). Nach einem neuen Passwort enden
  alle anderen Anmeldungen dieses Kontos.
- Nur Prepared Statements (PDO), kein SQL aus zusammengesetzten Strings
- Passwörter nur als Hash (`password_hash` / `password_verify`), 8 bis 72 Zeichen
- Der Passwort-Hash wird nie an den Browser gesendet
- `session_regenerate_id(true)` beim Login, Session-Cookie `HttpOnly` und `SameSite=Strict`
- Login-Fehler verraten nicht, ob die E-Mail existiert
- Warenkorb-Aktionen nur eingeloggt und nur für den eigenen Warenkorb
  (die User-ID kommt immer aus der Session, nie aus der Anfrage)
- Änderungen nur per POST mit JSON, fremde HTML-Formulare werden abgelehnt
- Texte aus der Datenbank werden vor der Anzeige entschärft: Produktdaten mit
  `esc()` in `script.js`, der Benutzername über `textContent`. HTML-Code in
  einem Produktnamen erscheint deshalb als Text. In PHP-Dateien, die selbst
  HTML ausgeben, wäre dafür `htmlspecialchars` nötig.
- Die Farben eines Produkts müssen das Format `#rrggbb` haben (Prüfung in der Datenbank).
- **Keine Kartendaten:** Gespeichert wird nur die Zahlungsart. Kreditkarten-
  nummern dürfen nur zertifizierte Zahlungsanbieter verarbeiten (PCI DSS).
  Ein echter Shop würde zu deren Seite weiterleiten.
- Zustimmung zu AGB und Datenschutz wird im Browser **und** in `order.php`
  geprüft und mit Zeitpunkt in `orders` gespeichert (Nachweis).
- Newsletter nur mit ausdrücklicher Zustimmung (Opt-in), Häkchen nicht vorausgewählt.
- Technische Fehlermeldungen landen im PHP-Fehlerlog, nicht im Browser
- **Wartungsmodus:** nur Admins schalten ihn im Browser um (Admin-Login, Rolle
  und CSRF-Token wie überall im Admin-Bereich). Das Vorschau-Cookie
  `tf_vorschau` enthält einen geheimen Zufallsschlüssel, den nur Admins beim Einschalten
  bekommen (Datei in `includes/wartung-vorschau/`); ein selbst gesetztes Cookie hilft
  Fremden nicht. Beim Beenden werden alle Schlüssel gelöscht.
  Der Schlüssel gilt nur, solange die Admin-Sitzung besteht: Abmelden (im Shop oder im
  Admin-Bereich), 30 Minuten Leerlauf oder Browser schliessen entziehen ihn.
- **Abmeldung nach Leerlauf:** Wer 30 Minuten lang nichts im Shop oder im Admin-Bereich
  macht, ist danach abgemeldet (`SESSION_IDLE_SECONDS` in `includes/config.php`). Die Seite
  zeigt „Deine Anmeldung ist abgelaufen“; der Warenkorb bleibt im Konto gespeichert.
- **Anmelde-Bremse:** Nach 10 falschen Passwörtern für eine E-Mail oder 100 von einer IP
  innerhalb von 15 Minuten antworten Shop- und Admin-Login mit „Bitte in N Minuten
  erneut versuchen“. Ein richtiges Passwort setzt den Zähler der E-Mail zurück.
- **Grenzen:** höchstens 256 KB pro Anfrage, höchstens 100 Zeilen bei Gast-Bestellung und
  Warenkorb-Übernahme. Untergeschobene Session-IDs werden ersetzt (`use_strict_mode`).
- **Sicherheits-Kopfzeilen** in `.htaccess` (CSP, nosniff, X-Frame-Options, Referrer-
  und Permissions-Policy, HSTS über HTTPS); SQL-, Log-, Sicherungs- und Skriptdateien
  sowie Ordnerlisten sind gesperrt.
- **Zwei Fenster:** Bestellt wird nur der Warenkorb, den das Fenster zeigt; weicht er
  ab, kommt 409 mit Erklärung und der Warenkorb wird neu angezeigt.
- **Fehlerseiten** verraten nichts über den Server: gesperrte Adressen (403)
  sehen aus wie „nicht gefunden“.
- **Abgelaufene Anmeldung:** Zeigt der Browser den Kunden noch als angemeldet
  (`account: true`), die Session ist aber abgelaufen, lehnen `order.php` und
  `tickets.php` mit 401 ab, statt still als Gast zu speichern; die Seite zeigt
  „Deine Anmeldung ist abgelaufen“ und wieder den Knopf *Anmelden*.
- **Datenbankverwaltung nur für Admins:** Der Link *Admin* unten auf der Seite ist für alle
  sichtbar (Admins finden ihn auch im Konto-Menü), führt aber zuerst zum Admin-Login (`api/admin/admin_login.php`). Der
  prüft Passwort **und** Rolle `admin` und setzt erst dann den Admin-Zugang in
  der Session. Ein normaler Shop-Login reicht nicht. `api/admin/admin_db.php` prüft bei
  jeder Anfrage den Admin-Zugang und liest die Rolle neu aus `users.role`
  (wird jemandem die Rolle entzogen, ist der Zugang sofort weg).
  *Admin abmelden* beendet nur den Admin-Zugang, Logout im Shop beides.
- Jede Änderung in der Datenbankverwaltung braucht zusätzlich ein geheimes
  CSRF-Token aus der Session (Header `X-CSRF-Token`).
- Tabellen- und Spaltennamen werden nie ungeprüft ins SQL eingesetzt: Vorhandene
  Namen werden mit `information_schema` abgeglichen, neue Namen dürfen nur
  `a–z`, `0–9` und `_` enthalten, Datentypen kommen aus einer festen Liste.
  Alle Werte gehen über Platzhalter (`?`).
- Support: Kunden sehen und beantworten nur ihre eigenen Anfragen (User-ID aus
  der Session), eine Bestellung lässt sich nur verknüpfen, wenn sie zum Konto
  gehört. Nachrichten werden mit `esc()` angezeigt (HTML erscheint als Text),
  höchstens 2000 Zeichen, 50 Nachrichten pro Anfrage. Spamschutz: verstecktes
  Feld und höchstens 5 Anfragen pro Stunde (pro Konto, Gäste pro IP), dazu höchstens
  50 in 15 Minuten für alle Konten eines Anschlusses. Gegen
  Wegwerf-Konten: höchstens 50 Registrierungen pro IP in 15 Minuten. Bei IPv6
  zählt das ganze Netz (/64), gleichzeitige Anfragen laufen nacheinander
  (`db_sperre()`). Die Support-Ansicht im Admin-Bereich
  braucht den Admin-Login und für Änderungen das CSRF-Token.
- Die 18 Tabellen des Shops und ihre Spalten können dort nicht gelöscht
  werden. Der Passwort-Hash wird nicht angezeigt, neue Benutzer entstehen nur
  über die Registrierung. Ein Admin kann sich nicht selbst die Rolle
  wegnehmen oder das eigene Konto löschen (sonst wäre niemand mehr Admin).

---

## Bearbeiten

- **Produkte ändern:** nur in der Datenbank: im Admin-Bereich der Website
  (Tabelle `products`, Zeile bearbeiten oder hinzufügen) oder in phpMyAdmin
  bei alwaysdata (`<konto>_shop` → `products` → *Bearbeiten*). Danach die Website neu laden (F5), die Änderung ist sofort da.
  - `animal`, `food_type`, `special` und `taste` genau wie im Filter-Dropdown
    von `index.html` schreiben (z. B. `Hund`, `Nassfutter`), sonst findet der
    Filter das Produkt nicht. Neue Werte zusätzlich als `<option>` in
    `index.html` eintragen.
  - `description` ist die Textzeile unter dem Produktnamen.
  - Änderungen in der Datenbank stehen nicht in `schema.sql`. Wer sie behalten
    will, trägt sie dort auch ein. Ein neuer Import setzt sonst alle
    Produkte auf den Stand von `schema.sql` zurück.
- **Im Browser (Admin):** Unten auf der Seite *Admin* (oder im Konto-Menü *Admin-Bereich*) klicken und im Admin-Login mit
  einem Admin-Konto anmelden.
  Links eine Tabelle anklicken: Zeilen hinzufügen, bearbeiten, löschen;
  Spalten ergänzen; mit *+ Neue Tabelle* eigene Tabellen anlegen (die Spalte
  `id` entsteht automatisch). Eigene Tabellen lassen sich wieder löschen,
  dafür muss man den Namen eintippen. Leeres Feld = `NULL` bzw. Standardwert.
  Weitere Admins: in `users` bei `role` den Wert `admin` wählen.
  **Admins im Projekt:** Quang, Aiyana und Dmitri (das Projektteam). Gesetzt wird
  die Rolle über die E-Mail-Adresse des Kontos, siehe Ende von
  `database/update_admin.sql`, oder im SQL-Editor mit `CALL sp_rolle_aendern(<user_id>, 'admin');`.
- **Häufige Fragen (FAQ):** im Admin-Bereich Tabelle `faq` öffnen. Zeile
  bearbeiten (Frage, Antwort), mit *+ Neue Zeile* eine Frage ergänzen,
  `sort_order` bestimmt die Reihenfolge, `visible` = 0 blendet eine Frage aus.
  Die Website zeigt die Änderung nach F5.
- **Support-Anfragen beantworten:** im Admin-Bereich Knopf *Support-Anfragen*.
- **Wartungsmodus** (z. B. während eines Uploads): im Admin-Bereich oben links
  *Wartung einschalten*. Kunden sehen dann eine freundliche Wartungsseite statt
  Fehlermeldungen; der Admin-Bereich bleibt erreichbar, und dein Browser sieht
  den Shop weiter als Vorschau (Cookie `tf_vorschau`). Danach *Wartung beenden*.
  Abgemeldet während der Wartung? Auf der Wartungsseite unten *Im Admin-Bereich
  anmelden* wählen (oder direkt `/admin.html` öffnen). Das normale
  Anmeldefenster im Shop ist in der Wartung zu, zeigt aber denselben Link.
  Ohne Admin-Bereich geht es auch in FileZilla: `wartung.aus` in `wartung.an`
  umbenennen (und zurück).
- **Farben:** oben in `css/style.css` unter `:root`
- **Adresse und E-Mail:** im Footer von `index.html`
- **Einrückung:** HTML, CSS, JavaScript und PHP mit zwei Leerzeichen.
  Einige produktspezifische Farben und Abstände stehen direkt im HTML
  beziehungsweise in den JavaScript-Vorlagen als `style`-Attribute.

---

## Testen

1. Als Gast zwei Produkte in den Warenkorb legen.
2. Registrieren: Oben rechts erscheint der Konto-Knopf mit Anfangsbuchstaben und Vorname, der Warenkorb ist übernommen.
3. Menge im Warenkorb ändern, Seite neu laden: Der Login und der Warenkorb bleiben.
4. Logout: Warenkorb ist leer. Wieder einloggen: Der Warenkorb ist wieder da.
5. Mit falschem Passwort einloggen: "E-Mail oder Passwort ist falsch."
6. Im Admin-Bereich oder in phpMyAdmin prüfen: `users`, `carts`, `login_log`, `cart_items` sind gefüllt.
7. Im Admin-Bereich den Preis eines Produkts ändern, Website neu laden: Der neue Preis erscheint.
8. Als Gast bestellen, ohne AGB-Häkchen: Bestellen ist nicht möglich. Mit
   Häkchen: "Danke … Bestellung Nr. …", der Warenkorb ist leer.
9. Eingeloggt bestellen, danach im Konto-Menü "Meine Bestellungen" öffnen: Die Bestellung erscheint.
10. Im Admin-Bereich oder in phpMyAdmin prüfen: `orders`, `order_items` und (mit Häkchen) `newsletter` sind gefüllt.
11. Ernährungsplan: Katze + Übergewicht → Plan mit "Katzen niemals hungern lassen" und dem Produkt "Leicht & Fit" (Katze). Hund + Diabetes → Futter-Zeile nur für Hunde. Ein Produkt aus dem Plan in den Warenkorb legen.
12. Katze + Chronische Nierenerkrankung + Diabetes wählen → Hinweis "Mehrere Krankheiten" mit Text zu Niere + Diabetes, zwei Abschnitte und ein gemeinsamer Bereich "Empfohlene Produkte".
13. Als Gast "Einloggen und Plan speichern" → Login. Eingeloggt "Plan speichern", dann im Konto-Menü "Meine Ernährungspläne": Plan anzeigen und löschen.
14. Link *Admin* unten auf der Seite: Admin-Login erscheint (auch wenn man im Shop schon eingeloggt ist). Mit Kundenkonto: "Dieses Konto hat keine Admin-Rechte." Mit Admin-Konto: Tabelle `lieferanten` mit Spalte `firma` (Text) erstellen, eine Zeile einfügen, bearbeiten, löschen, Tabelle wieder löschen. `products` kann nicht gelöscht werden, die Spalte `price` auch nicht.
15. Support als Gast: Menüpunkt "Support", eine Frage aufklappen, Formular
    ausfüllen und senden → "Danke! Deine Anfrage Nr. … ist eingegangen."
    Ohne Kategorie oder Nachricht lässt sich nicht senden.
16. Support eingeloggt: Name und E-Mail sind ausgefüllt und grau, eine eigene
    Bestellung auswählen, senden. Im Konto-Menü "Meine Support-Anfragen" öffnen: Anfrage mit
    Status "offen", weitere Nachricht schreiben.
17. Im Admin-Bereich "Support-Anfragen": Anfrage anklicken, antworten → Status
    "in Bearbeitung". Status auf "erledigt" setzen. Im Shop (Seite neu laden)
    hat der Konto-Knopf einen orangen Punkt, im Menü steht bei "Meine
    Support-Anfragen" eine 1. Öffnen: Die Antwort ist mit "Neue Antwort"
    markiert, danach sind Punkt und Zahl weg. Schreibt der Kunde weiter, ist
    die Anfrage wieder "offen". Unten *Anfrage löschen* → Rückfrage → die
    Anfrage verschwindet aus der Liste und beim Kunden.
18. Kopfbereich: Konto-Menü mit der Maus und mit Tastatur (Pfeiltasten,
    Escape) bedienen; als Kunde ohne Admin-Rolle fehlt "Admin-Bereich". Auf
    dem Handy (390 px) stehen Logo, Konto-Knopf und Warenkorb in einer Zeile.
19. Wartungsmodus: im Admin-Bereich einschalten → in einem privaten Fenster
    erscheint „Wir sind gleich wieder für dich da“, der Admin-Bereich und (im
    eigenen Browser) der Shop gehen weiter. Im Shop abmelden → Wartungsseite →
    *Im Admin-Bereich anmelden* → wieder drin. Ausschalten → Shop wieder für alle.
20. Eine falsche Adresse (z. B. `/gibts-nicht`) öffnen → „Diese Seite haben wir
    nicht gefunden“ mit Links zurück in den Shop.
21. Produkte: "Sortieren nach" Preis und Name; "In den Warenkorb" zeigt kurz
    "Hinzugefügt", die Zahl am Warenkorb steigt.
22. **Automatisch** (46 Tests, beide Modi): zwei Testserver mit Test-DB
    (`DB_PROCEDURES` true/false), ein Konto in der Test-DB zum Admin machen, dann
    `TEST_ADMIN_EMAIL=… TEST_ADMIN_PASSWORT=… python tools/tests/run.py --url http://127.0.0.1:8101 --url http://127.0.0.1:8102`.
    Prüft u. a. abgelaufene Anmeldung (kein stilles Speichern als Gast),
    Höchstmenge 99, Plan nach dem Anmelden speichern, Doppelklicks im Plan und im
    Admin-Bereich, Bestätigung trotz geschlossenem Dialog, Meldungen über Dialogen,
    Datenbank weg, Warenkorb neu laden nach einem Ladefehler beim Anmelden,
    Menge eintippen (auch 0, 150, leer), Warenkorb leeren mit Rückfrage,
    Kategorie-Spalten (Anzahl und Filter), Hüpfen der Packung, Kopf ohne Umbruch.
    Anleitung oben in `run.py`. **Nie gegen die echte Website.**

## Stored Procedures

`database/procedures.sql` legt 45 gespeicherte Prozeduren an. Sie machen
dasselbe wie die PHP-Dateien, laufen aber direkt in der Datenbank. Die ersten
10 sind die wichtigsten Abläufe zum Zeigen, die weiteren 16 braucht die
Website zusätzlich (bei alwaysdata läuft sie mit `DB_PROCEDURES = true`).
`sp_rolle_aendern` ist für Admins im SQL-Editor gedacht. Die letzten 12
(`sp_faq_liste`, `sp_support_…`) gehören zum Support.
MySQL Workbench: Datei öffnen, Blitz-Symbol, danach z. B.:

```sql
CALL sp_produkte_filtern('Hund', NULL);
CALL sp_warenkorb_hinzufuegen(1, 3, 2);
CALL sp_warenkorb_anzeigen(1);
CALL sp_bestellung_aufgeben(1, 'Max', 'Muster', 'max@beispiel.ch', '079 123 45 67',
  'Hauptstrasse 1', '8213', 'Neunkirch', 'Rechnung', @bestellung);
SELECT @bestellung;
CALL sp_ernaehrungsplan(1, 'Hund');
CALL sp_umsatz_pro_produkt();
CALL sp_support_liste('offen');
CALL sp_support_verlauf(1);
```

| Prozedur | Aufgabe |
|---|---|
| `sp_produkte_filtern(tier, futterart)` | Produkte filtern, `NULL` = alle |
| `sp_benutzer_registrieren(name, email, hash, OUT id)` | User und Warenkorb in einer Transaktion anlegen |
| `sp_login_protokollieren(user_id, ip)` | Eintrag in `login_log` |
| `sp_login_log_aufraeumen(monate)` | Datenschutz: Login-Einträge älter als `monate` löschen (Website: 6, bei jedem Login) |
| `sp_support_ip_leeren(tage)` | Datenschutz: IP-Adresse von Support-Anfragen älter als `tage` leeren (Website: 1) |
| `sp_warenkorb_anzeigen(user_id)` | Positionen mit Zwischensumme |
| `sp_warenkorb_hinzufuegen(user_id, product_id, menge)` | Hinzufügen oder Menge erhöhen (höchstens 99) |
| `sp_warenkorb_entfernen(user_id, product_id)` | Position löschen |
| `sp_bestellung_aufgeben(user_id, …, zahlungsart, OUT order_id)` | Warenkorb als Bestellung speichern und leeren (Transaktion, Fehler bei leerem Warenkorb) |
| `sp_bestellungen_anzeigen(user_id)` | Meine Bestellungen |
| `sp_ernaehrungsplan(condition_id, tier)` | Schritte und passende Produkte |
| `sp_umsatz_pro_produkt()` | Verkaufte Menge und Umsatz pro Produkt |
| `sp_benutzer_suchen(email)` | User für Login und Registrierung |
| `sp_passwort_aendern(user_id, hash)` | Neuen Passwort-Hash speichern (im SQL-Editor der Website darf man das Passwort im Klartext angeben, der Server hasht es) |
| `sp_benutzer_rolle(user_id)` | Rolle `kunde`/`admin` |
| `sp_rolle_aendern(user_id, 'admin')` | Rolle auf `kunde` oder `admin` setzen; andere Werte, unbekannte User und das Entfernen des letzten Admins werden abgelehnt |
| `sp_warenkorb_id(user_id)` | Nummer des Warenkorbs |
| `sp_warenkorb_menge_aendern(user_id, product_id, delta)` | Menge ändern, bei 0 entfernen |
| `sp_gastbestellung_anlegen(…, OUT order_id)` | Bestellung eines Gasts (ohne User) |
| `sp_bestellposition_hinzufuegen(order_id, product_id, menge)` | Position mit aktuellem Namen und Preis |
| `sp_bestellung_total_berechnen(order_id)` | Total aus den Positionen rechnen |
| `sp_newsletter_anmelden(email)` | Newsletter-Anmeldung |
| `sp_krankheiten_liste()` | Krankheiten für den Ernährungsplan |
| `sp_kombinationshinweise('1,4')` | Hinweise zu mehreren Krankheiten |
| `sp_plan_speichern(user_id, tier, name, '1,4', OUT plan_id)` | Plan speichern |
| `sp_plan_loeschen(plan_id, user_id)` | Eigenen Plan löschen |
| `sp_plaene_anzeigen(user_id)` | Meine Pläne |
| `sp_faq_liste()` | Sichtbare häufige Fragen in der festgelegten Reihenfolge |
| `sp_support_anzahl_stunde(user_id, ip)` | Anfragen der letzten Stunde: mit User nur die des Kontos, sonst Gast-Anfragen der IP (Spamschutz) |
| `sp_support_anfrage_anlegen(user_id, order_id, name, email, kategorie, betreff, nachricht, ip, OUT ticket_id)` | Anfrage mit erster Nachricht anlegen (Transaktion; die Bestellung muss zum User gehören) |
| `sp_support_meine(user_id)` | Meine Anfragen mit allen Nachrichten |
| `sp_support_nachricht(ticket_id, user_id, 'kunde'/'support', text)` | Nachricht schreiben; Kunden nur zur eigenen Anfrage; Status wechselt automatisch |
| `sp_support_liste(status)` | Alle Anfragen für Admins (`NULL` = alle), offene zuerst |
| `sp_support_verlauf(ticket_id)` | Eine Anfrage und ihre Nachrichten (2 Ergebnisse) |
| `sp_support_status(ticket_id, status)` | Status auf offen, in Bearbeitung oder erledigt setzen |

Fehler meldet eine Prozedur mit `SIGNAL` (z. B. „Der Warenkorb ist leer.“),
Transaktionen werden bei einem Fehler mit `ROLLBACK` zurückgesetzt.
Ob die Website die Prozeduren aufruft, entscheidet `DB_PROCEDURES` in
`includes/config.local.php` (siehe *Online stellen*). Getestet mit MySQL 8
(Workbench) und MariaDB 10.11.

### SQL-Editor im Admin-Bereich

In `admin.html` öffnet der Knopf *SQL-Editor (CALL)* ein Eingabefenster und
ein Ausgabefenster. Dort ruft ein Admin die Prozeduren direkt auf der Website
auf, ohne phpMyAdmin oder Workbench, z. B. `CALL sp_umsatz_pro_produkt();`.
Rechts stehen alle Prozeduren mit ihren Parametern; ein Klick fügt eine
Vorlage ein. Ausführen mit dem Knopf oder **Strg + Enter**. Die Ausgabe zeigt
jedes Ergebnis als Tabelle, OUT-Parameter (z. B. `@user_id`) als eigene
Tabelle *OUT-Variablen*, und Fehler aus der Prozedur (`SIGNAL`) im Klartext.

Erlaubt ist **genau ein** Befehl `CALL sp_name(...)`. Als Werte gehen Zahlen,
Text in `'…'`, `NULL`, `TRUE`/`FALSE` und Variablen `@name`. Der Server
(`api/admin/sql_editor.php`) führt den eingegebenen Text nie direkt aus: Er
zerlegt den Befehl, prüft den Namen in `information_schema.ROUTINES` und die
Anzahl Werte, und setzt die Werte über Platzhalter (`?`) ein. `SELECT`,
`DELETE`, `DROP`, Unterabfragen oder ein zweiter Befehl werden abgelehnt.
Passwort-Hashes (z. B. bei `sp_benutzer_suchen`) erscheinen als
„••• (versteckt)“. Pro Ergebnis werden höchstens 500 Zeilen angezeigt.

Zwei Sonderfälle:
- **Passwort ändern:** `CALL sp_passwort_aendern(2, 'NeuesPasswort123');`
  Der Server prüft die Länge (8–72 Zeichen wie bei der Registrierung) und
  speichert nur den Hash (`password_hash`). Das Passwort erscheint nicht in
  der Ausgabe. In Workbench oder phpMyAdmin dagegen nie Klartext übergeben,
  sonst klappt der Login nicht mehr.
- **Rolle wechseln:** `CALL sp_rolle_aendern(2, 'admin');` bzw. `'kunde'`.
  Sich selbst die Admin-Rolle wegnehmen geht nicht (wie in der
  Datenbankverwaltung), und der letzte Admin bleibt immer Admin. Der User
  meldet sich danach neu im Admin-Bereich an.

Fehlen die Prozeduren in der Datenbank, zeigt der Editor einen Hinweis statt
der Liste. Steht `DB_PROCEDURES` nicht auf `true`, funktioniert der Editor
trotzdem (mit Hinweis, dass die Website selbst sie nicht nutzt).

## Entscheidungen im Projektverlauf

Wichtige Entscheidungen, damit man nachvollziehen kann, warum das Projekt so
aufgebaut ist:

| Thema | Entscheidung | Grund |
|---|---|---|
| Warenkorb vor dem Login | Als Gast im Browser (`localStorage`), beim Login oder bei der Registrierung in die Datenbank übernommen | `carts` braucht einen User. So geht der Gast-Warenkorb trotzdem nicht verloren. |
| Ein Warenkorb pro User | Wird bei der Registrierung angelegt, beim Login nötigenfalls nachgeholt | Erfüllt die 1 : 1-Beziehung `users` – `carts` |
| Produkte | Zuerst fest in `script.js`, dann in die Datenbank verschoben (`products.php`) | Preise und Namen nur an einer Stelle ändern, in der Datenbank |
| `schema.sql` | Fehlte zu Beginn und wurde nach dem geplanten Datenmodell neu erstellt, danach um Produkt- und Bestelltabellen erweitert | Eine Datei, mit der sich die ganze Datenbank aufbauen lässt |
| Bestellen | Auch als Gast möglich, mit Kontaktdaten, Lieferadresse, Pflicht-Zustimmung zu AGB und Datenschutz, Newsletter freiwillig | Realistischer Ablauf eines Online-Shops |
| Zahlung | Nur die Zahlungsart wird gespeichert, keine Kartendaten | Kartendaten dürfen nur zertifizierte Zahlungsanbieter verarbeiten (PCI DSS) |
| Löschregeln | Standard `CASCADE`, Ausnahmen `SET NULL` (Bestellungen bleiben) und `RESTRICT` (bestellte Produkte) | Bestellungen sind Geschäftsunterlagen und müssen erhalten bleiben |
| Ordnerstruktur | Dateien nach Aufgabe sortiert (`api/`, `includes/`, `database/` …), nicht öffentliche Ordner gesperrt | Übersicht und Sicherheit |
| API-Unterordner (2026-11-27) | Die 12 PHP-Dateien in `api/` nach Thema aufgeteilt: `konto/`, `shop/`, `ernaehrungsplan/`, `admin/` | Man findet eine Datei schneller und sieht sofort, wozu sie gehört |
| Stored Procedures | Die Abläufe stehen als Prozeduren in `database/procedures.sql`, PHP ruft sie mit `CALL` auf (Schalter `DB_PROCEDURES = true` in `config.local.php`). Der Weg mit Prepared Statements bleibt im Code als Notlösung (`DB_PROCEDURES = false`). | Die Logik liegt in der Datenbank und lässt sich in Workbench und im SQL-Editor vorführen. Fehlen die Prozeduren einmal, läuft der Shop trotzdem weiter. |
| Ernährungsplan | Pläne in der Datenbank (`conditions`, `plan_steps`), Produkte über `product_conditions` verknüpft, neuer Wert `Diät` im Spezialfutter-Filter | Pläne und Zuordnungen lassen sich in der Datenbank ändern, ohne Code anzupassen. Unterschiede zwischen Hund und Katze (z. B. Diabetes) über `plan_steps.animal`. |
| Ernährungsplan für Kunden | Bereich nach oben verschoben, Auswahl mit Kacheln statt Dropdowns, Pläne im Konto speicherbar | Kunden sollen den Plan selbst finden, übersichtlich auswählen und später wieder öffnen können |
| Mehrere Krankheiten | Mehrfachauswahl, pro Krankheit ein Abschnitt, empfohlene Produkte in einem gemeinsamen Bereich (ohne Doppelte, mit "Passt zu"), Hinweise zu Kombinationen in `combination_notes`, gespeicherte Pläne über `saved_plan_conditions` (N : M) | Ein Tier kann mehrere Krankheiten haben. Ein automatisch gemischter Plan wäre medizinisch nicht sicher, darum entscheidet die Tierarztpraxis, was Vorrang hat. |
| Bestehende Produkte im Plan | Nur dort zugeordnet, wo sie passen (Senior-Futter bei Gelenkproblemen), für alle Kategorien zusätzlich neue Diät-Produkte | «Getreidefrei» ist z. B. nicht automatisch für Allergiker geeignet |
| Zugangsdaten | In `includes/config.local.php`, nicht in Git | Passwörter gehören nicht in ein öffentliches Repository |
| Datenbankverwaltung | Eigene Seite `admin.html` mit Rolle `admin` in `users`, Änderungen über feste Aktionen (Zeilen, Tabellen, Spalten) statt freiem SQL-Feld; Shop-Tabellen geschützt | Admins sollen ohne phpMyAdmin arbeiten können. Ein freies SQL-Feld könnte mit einem Tippfehler den ganzen Shop löschen. |
| Support (2026-12-12) | FAQ aus der Datenbank, Anfrage-Formular auch für Gäste, "Anfragen" mit Verlauf für Kunden, Support-Ansicht im Admin-Bereich; Antworten nur auf der Website, keine automatischen E-Mails | Gleiches Muster wie "Bestellungen" und "Meine Pläne". Gäste können auch bestellen und brauchen deshalb Hilfe. E-Mail-Versand bräuchte weitere Zugangsdaten und landet bei Gratis-Hosting oft im Spam; die Antwort in der Datenbank geht nicht verloren. |
| SQL-Editor (2026-11-27) | Im Admin-Bereich ein Eingabe- und Ausgabefenster, aber nur für `CALL` von Prozeduren `sp_…`; der Server zerlegt den Befehl und setzt Werte über Platzhalter ein | Prozeduren sollen sich auf der Website vorführen lassen. Ein freies SQL-Feld bleibt zu gefährlich (siehe Datenbankverwaltung), Prozeduren machen nur, was in `procedures.sql` festgelegt ist. |
| Hosting | Kostenlos bei alwaysdata (Plan *Free*), Upload mit FileZilla nach `www/`, Datenbank mit angepasster `schema.sql` und `procedures.sql` | Schulprojekt ohne Budget; alwaysdata erlaubt Stored Procedures und zeigt keine Werbung. Der Datenbankname ist vorgegeben (`<konto>_shop`), darum ohne `CREATE DATABASE`/`USE`. |

## Hinweise

- Schulprojekt: Produkte und Preise sind Beispiele. Bestellungen werden
  gespeichert, aber nicht geliefert und nicht bezahlt.
- AGB und Datenschutzerklärung sind Mustertexte und keine Rechtsberatung.
- Gewicht und Alter dienen nur der beispielhaften Produktauswahl, nicht als Fütterungsempfehlung.
- Die Ernährungspläne sind allgemeine Orientierung, keine Diagnose und keine
  tierärztliche Beratung. Die Diät-Produkte sind Beispielprodukte.
- Ohne Server (Datei direkt geöffnet) gibt es keine Produkte, weil sie aus
  der Datenbank kommen. Die Seite zeigt dann einen Hinweis, dass der Server fehlt.
