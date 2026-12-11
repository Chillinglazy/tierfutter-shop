# Tierfutter-Shop (Schulprojekt)

Kleiner Online-Shop für Tierfutter mit Registrierung, Login, Warenkorb,
Bestellung und Ernährungsplan. Der Shop ist eine einzige Seite (`index.html`), dazu kommen
AGB und Datenschutzerklärung. Bestellen geht mit Konto oder als Gast.

- **Frontend:** HTML, CSS, JavaScript (ohne Framework, ohne Build)
- **Backend:** PHP 8 mit PDO
- **Datenbank:** MySQL / MariaDB (XAMPP), Datenbank `tierfutter_shop`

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

**Umgebung (aktuell)**
- Website: online bei InfinityFree (PHP 8, MySQL/MariaDB), siehe *Online stellen*
- Lokal: nur MySQL Community Server 8 mit MySQL Workbench (kein XAMPP mehr).
  SQL-Dateien in Workbench öffnen und mit dem Blitz-Symbol ausführen.
- Alle SQL-Skripte laufen mit MySQL 8 und MariaDB.

**Umgebung (früher)**
- Windows mit XAMPP Control Panel v3.3.0 (Apache, MariaDB 10.4, PHP 8.2)
- phpMyAdmin oder MySQL Workbench zum Verwalten der Datenbank
- Eigene Datenbank `tierfutter_shop`. Die vorhandenen Datenbanken
  `phpmyadmin` und `test` werden nicht verändert.

---

## Projektstand

| Bereich | Stand |
|---|---|
| Landingpage mit Produktfilter (`index.html`, `css/style.css`, `js/script.js`) | ✅ fertig |
| Produkte aus der Datenbank (`api/shop/products.php`), Änderung in phpMyAdmin sofort sichtbar | ✅ fertig |
| Datenbankschema mit echten Produkten (`database/schema.sql`) | ✅ fertig, in MariaDB 10.4 (XAMPP) getestet |
| Registrierung (Name, E-Mail, Passwort) | ✅ fertig |
| Login / Logout mit Session und Login-Protokoll | ✅ fertig |
| Warenkorb in der Datenbank (eingeloggt) | ✅ fertig |
| Gast-Warenkorb im Browser, Übernahme beim Login | ✅ fertig |
| Anzeige des eingeloggten Users im Header | ✅ fertig |
| Bestellung mit Kontaktdaten, Lieferadresse und Zahlungsart (auch als Gast) | ✅ fertig |
| Pflicht-Zustimmung zu AGB und Datenschutz, Newsletter freiwillig | ✅ fertig |
| "Meine Bestellungen" für eingeloggte User | ✅ fertig |
| Ernährungsplan für 7 Krankheiten/Kategorien mit passenden Produkten (`api/ernaehrungsplan/diet_plan.php`) | ✅ fertig |
| 14 Diät-Produkte (Hund und Katze) für den Ernährungsplan | ✅ fertig |
| Ernährungsplan oben auf der Startseite, Auswahl mit Kacheln, Knopf im Hero-Bereich | ✅ fertig |
| "Meine Pläne": Ernährungspläne im Kundenkonto speichern, anzeigen, löschen (`api/ernaehrungsplan/saved_plans.php`) | ✅ fertig |
| Mehrere Krankheiten gleichzeitig wählen: kombinierter Plan mit Hinweisen zu Kombinationen | ✅ fertig |
| AGB- und Datenschutz-Seite (Mustertexte) | ✅ fertig |
| Online stellen bei InfinityFree: https://tierfutter-shop.great-site.net | ✅ online |
| Admin-Rolle und Datenbankverwaltung im Browser (`admin.html`, `api/admin/admin_db.php`), Knopf *⚙ Admin* im Header mit eigenem Admin-Login | ✅ fertig |
| SQL-Editor im Admin-Bereich: Stored Procedures mit `CALL` aufrufen, Ergebnisse als Tabelle (`api/admin/sql_editor.php`) | ✅ fertig |
| Echte Zahlung / Lieferung | ❌ nicht geplant (Schulprojekt) |
| "Passwort vergessen" | ⏳ optional, falls am Schluss noch Zeit bleibt |

---

## Installation (XAMPP, früherer lokaler Betrieb)

> Wird nicht mehr verwendet. Die Website läuft bei InfinityFree, lokal gibt es
> nur noch MySQL 8 mit Workbench. Die Anleitung bleibt für die Dokumentation.

PHP läuft nur über den Apache-Server, nicht beim Doppelklick auf
`index.html` und nicht mit "Live Server".

1. **Projekt für Apache verfügbar machen.** Entweder den Projektordner nach
   `C:\xampp\htdocs\tierfutter-shop` kopieren bzw. dorthin klonen, oder ihn an
   seinem Ort lassen und in `htdocs` nur eine Verknüpfung (Junction) darauf
   anlegen. Dann gibt es keine zweite Kopie. Einmalig in der
   Eingabeaufforderung (cmd) ausführen, `<Projektordner>` durch den eigenen
   Pfad ersetzen:
   ```
   mklink /J C:\xampp\htdocs\tierfutter-shop "<Projektordner>"
   ```
   Wird der Projektordner verschoben oder umbenannt, die Verknüpfung in
   `htdocs` löschen und neu anlegen. Beim Löschen der Verknüpfung bleibt der
   Projektordner erhalten.
2. **Zugangsdaten anlegen:** Im Ordner `includes/` die Datei
   `config.local.example.php` kopieren und die Kopie in `config.local.php`
   umbenennen. Für XAMPP passen die Werte so
   (Benutzer `root`, kein Passwort). Sonst Benutzer und Passwort dort ändern.
   `config.local.php` wird nicht in Git gespeichert.
3. **XAMPP Control Panel:** Apache und MySQL starten.
4. **Datenbank importieren** mit phpMyAdmin:
   - `http://localhost/phpmyadmin` öffnen
   - Links oben auf das Haus-Symbol klicken (keine Datenbank auswählen)
   - Reiter *Importieren* → *Datei auswählen* → `database/schema.sql` → unten *Importieren*
   - Links erscheint `tierfutter_shop` mit 14 Tabellen, `products` enthält 21 Produkte
   - **Achtung:** Das Skript löscht die Tabellen in `tierfutter_shop` und
     legt sie neu an. Alle Benutzer, Warenkörbe und Bestellungen gehen dabei
     verloren. Die Datenbanken `phpmyadmin` und `test` werden nicht verändert.
   - **Bestehende Datenbank ohne Bestellungen?** Statt `schema.sql` nur
     `database/update_orders.sql` importieren. Das Skript legt nur die
     Tabellen `orders`, `order_items` und `newsletter` an, alle anderen Daten
     bleiben erhalten.
   - **Bestehende Datenbank ohne Ernährungsplan?** Zusätzlich
     `database/update_ernaehrungsplan.sql` importieren. Das Skript legt
     `conditions`, `plan_steps`, `product_conditions`, `combination_notes`,
     `saved_plans` und `saved_plan_conditions` an und ergänzt die
     Diät-Produkte (IDs 9 bis 22). Alle anderen Daten bleiben erhalten. Wer
     eine ältere Version schon importiert hat, importiert die Datei einfach
     noch einmal: Sie rüstet fehlende Teile nach und übernimmt gespeicherte
     Pläne in die neue Struktur.
   - **Bestehende Datenbank ohne Admin-Rolle?** Zusätzlich
     `database/update_admin.sql` importieren. Das Skript ergänzt in `users`
     die Spalte `role` (alle bisherigen Benutzer sind `kunde`). Es läuft mit
     MariaDB (XAMPP) und mit MySQL 8 (z. B. MySQL Workbench, dort das ganze
     Skript mit dem Blitz-Symbol ausführen).
5. **Im Browser öffnen:** `http://localhost/tierfutter-shop/`
6. **Admin festlegen (optional):** In phpMyAdmin → `tierfutter_shop` →
   Reiter *SQL* ausführen:
   `UPDATE users SET role = 'admin' WHERE email = 'deine@email.ch';`
   Danach im Header auf *⚙ Admin* klicken und mit diesem Konto im
   Admin-Login anmelden. Erst dann öffnet sich die Datenbankverwaltung
   (`admin.html`).

---

## Online stellen (InfinityFree)

**Live:** https://tierfutter-shop.great-site.net (kostenloses Hosting bei
InfinityFree, PHP 8 und MySQL/MariaDB).

Der Code musste dafür kaum geändert werden: Alle Pfade sind relativ
(`api/shop/products.php`), der Shop läuft deshalb im Hauptordner (`htdocs/`)
genauso wie lokal im Unterordner `tierfutter-shop/`. Die Zugangsdaten stehen
schon getrennt vom Code in `includes/config.local.php`.

### Ablauf

1. **Konto und Website:** Auf infinityfree.com registrieren, im Client Area
   *Create Account* und eine Subdomain wählen (hier
   `tierfutter-shop.great-site.net`).
2. **Datenbank anlegen:** Im Control Panel unter *MySQL Databases* eine
   Datenbank erstellen (Name `shop` → `if0_<Kontonummer>_shop`). Oben stehen
   *MySQL Hostname* (z. B. `sql301.infinityfree.com`), *Username* und
   *Password* (Augen-Symbol).
3. **Datenbank importieren:** Neben der Datenbank auf *Admin* (phpMyAdmin),
   links die Datenbank anklicken, *Importieren*. Importiert wird `schema.sql`
   **ohne** die Zeilen `CREATE DATABASE …` und `USE tierfutter_shop;` (auf
   Shared Hosting ist der Datenbankname vorgegeben) und mit
   `SET NAMES utf8mb4;` am Anfang (damit Umlaute stimmen). Im lokalen
   Upload-Paket heisst diese Datei `datenbank-import.sql`.
4. **Dateien hochladen:** Im *File Manager* den Ordner `htdocs/` öffnen, die
   Beispieldatei löschen und hochladen: `index.html`, `agb.html`,
   `datenschutz.html`, `.htaccess`, `api/`, `css/`, `js/`, `assets/`,
   `includes/` (am einfachsten als ZIP hochladen und dort entpacken).
   `index.html` muss direkt in `htdocs/` liegen. Nicht hochladen: `.git/`,
   `database/`, `Abgabe/`, `README.md`, `CLAUDE.md`, `EER-Diagramm.png`.
5. **Zugangsdaten:** Auf dem Server `includes/config.local.php` mit Host,
   Datenbankname, Benutzer und Passwort aus Schritt 2 füllen (Vorlage
   `config.local.example.php`; der Host ist **nicht** `localhost`).
6. **Testen:** Adresse öffnen, Produkte erscheinen, registrieren, bestellen,
   Ernährungsplan ausprobieren. Optional unter *Free SSL Certificates* ein
   Zertifikat für `https://` anlegen.

**Update Datenbankverwaltung (Admin):** Auf dem Server diese Dateien neu
hochladen bzw. ersetzen: `index.html`, `admin.html`, `js/script.js`,
`js/admin.js`, `css/admin.css`, `api/admin/admin_db.php`, `api/admin/admin_login.php`,
`api/konto/login.php`, `api/konto/session.php`, `includes/config.php` (die vorhandene
`includes/config.local.php` **nicht** überschreiben, sonst ist das
Datenbank-Passwort weg). In phpMyAdmin der
Online-Datenbank (Reiter *SQL*) den Inhalt von `database/update_admin.sql`
**ohne** die Zeile `USE tierfutter_shop;` ausführen und danach das eigene Konto mit `UPDATE users SET role = 'admin' WHERE email = '…';`
zum Admin machen (ohne `USE`, der Datenbankname ist vorgegeben).

Das lokale Upload-Paket (Ordner `online-upload/`: `htdocs/`, ZIP,
`datenbank-import.sql`, `ANLEITUNG.md`) ist in `.gitignore` eingetragen,
weil seine `config.local.php` das echte Passwort enthält.

## Online stellen mit Stored Procedures (alwaysdata)

InfinityFree erlaubt keine Stored Procedures. Bei **alwaysdata** (Gratis-Plan
„Free“: 1 GB Speicher, ohne Werbung, PHP und MariaDB) darf man eigene
Prozeduren anlegen. Dort ruft die Website die Abläufe mit `CALL` auf.

**Schalter statt zweiter Code-Version:** In `includes/config.local.php` steht
`const DB_PROCEDURES = true;`. Dann rufen die PHP-Dateien die Prozeduren aus
`database/procedures.sql` auf (`db_call()` in `includes/config.php`). Fehlt die
Zeile (wie auf InfinityFree) oder steht `false`, arbeiten dieselben Dateien wie
bisher mit Prepared Statements. So bleibt die InfinityFree-Seite unverändert
lauffähig, und beide Anbieter bekommen exakt denselben Code.
Nur `api/admin/admin_db.php` (Datenbankverwaltung) arbeitet immer mit normalem
SQL, weil Tabellen und Spalten dort erst zur Laufzeit feststehen.

Ablauf in Kurzform (ausführlich in `ANLEITUNG.md` im Upload-Paket
`online-upload-alwaysdata/`):

1. Konto auf alwaysdata.com (Plan *Free*), Website `<konto>.alwaysdata.net`.
2. Im Panel *Datenbanken → MySQL* eine Datenbank `<konto>_shop` anlegen.
3. In phpMyAdmin (https://phpmyadmin.alwaysdata.com) die Datenbank wählen und
   nacheinander importieren: `1_datenbank-import.sql` (= `schema.sql` ohne
   `CREATE DATABASE`/`USE`), dann `2_procedures-online.sql` (=
   `procedures.sql` ohne den festen Datenbanknamen `tierfutter_shop.`).
4. Dateien per FTP (FileZilla) in den Ordner `www/` hochladen.
5. `www/includes/config.local.php` mit Host `mysql-<konto>.alwaysdata.net`,
   Datenbank, Benutzer, Passwort und `DB_PROCEDURES = true` hochladen.

### Fehlersuche

Der Shop zeigt Fehlerdetails absichtlich nicht im Browser. Am schnellsten
grenzt man einen Fehler ein, indem man die API direkt aufruft:
`https://tierfutter-shop.great-site.net/api/shop/products.php`.

| Anzeige | Ursache | Lösung |
|---|---|---|
| `Serverfehler. Bitte später erneut versuchen.` | Keine Verbindung zur Datenbank | Passwort, Host und Datenbankname in `includes/config.local.php` prüfen. **So war es beim ersten Test:** Es stand noch der Platzhalter statt des MySQL-Passworts drin, deshalb erschienen keine Produkte. |
| `config.local.php fehlt` | Datei nicht hochgeladen | Datei nach `htdocs/includes/` legen |
| Seite nicht gefunden (404) | Dateien im falschen Ordner, z. B. `htdocs/htdocs/` | Inhalt eine Ebene höher verschieben |
| `{"products":[]}` | Import in eine andere Datenbank | Richtige Datenbank anklicken, Import wiederholen |
| Umlaute kaputt (`Ã¼`) | Import ohne UTF-8 | Import mit `SET NAMES utf8mb4;` wiederholen |
| Symbole im Ernährungsplan als `?` oder `??` | Datenbank wurde mit Zeichensatz `latin1` angelegt (Standard bei InfinityFree). Die Tabellen bekamen diesen Zeichensatz, Emojis lassen sich darin nicht speichern. **So war es beim zweiten Upload.** | Online-Variante von `database/update_utf8mb4.sql` (ohne `USE`) importieren. Seitdem legt `schema.sql` jede Tabelle ausdrücklich mit `utf8mb4` an. |
| alwaysdata: `Serverfehler`, obwohl die Zugangsdaten stimmen | `2_procedures-online.sql` fehlt (PROCEDURE … does not exist) | `2_procedures-online.sql` in die richtige Datenbank importieren oder vorübergehend `DB_PROCEDURES = false` setzen |
| Produkte als JSON, Seite trotzdem leer | Alte Dateien im Browser-Cache | **Strg + F5** |
| Neue Knöpfe/Änderungen fehlen nach dem Upload (z. B. *⚙ Admin*) | Browser zeigt die alte `index.html` aus dem Cache | **Strg + F5** oder Inkognito-Fenster. Seit dem 20.11.2026 sagt `.htaccess` dem Browser, HTML-Seiten nicht zwischenzuspeichern. |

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
│   └── admin/          Admin-Login, Datenbankverwaltung, SQL-Editor
├── includes/           PHP-Dateien, die nur eingebunden werden (gesperrt)
├── database/           SQL-Skripte für phpMyAdmin (gesperrt)
├── tools/optik/        Optik-Prüfer (klickt alles an, findet optische Fehler; nicht hochladen)
├── docs/               Projekt-Konzept, Anleitung Optik-Prüfer (nicht hochladen)
├── archiv/             Sicherungen und alte Dateien (nicht hochladen)
├── .claude/agents/     KI-Agent „Optik-Prüfer“
├── README.md           Projektdokumentation (gesperrt)
├── CLAUDE.md, AGENTS.md  Projektregeln für Claude / andere KI-Werkzeuge (gesperrt)
├── STAND.md            Aktueller Stand und offene Punkte (gesperrt)
├── ENTSCHEIDE.md       Entscheide mit Datum und Grund (gesperrt)
├── verlauf.md          Was wann gemacht wurde (gesperrt)
├── .htaccess           Sperrt Dateien, die nicht zur Website gehören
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
| `index.html` | Aufbau der Seite, Ernährungsplan, Filter, Dialoge für Warenkorb, Login/Registrierung, Bestellformular, Bestellungen und "Meine Pläne" |
| `admin.html`, `js/admin.js`, `css/admin.css` | Datenbankverwaltung für Admins: Tabellen anzeigen, Zeilen hinzufügen/bearbeiten/löschen, Tabellen erstellen/löschen, Spalten ergänzen/löschen, SQL-Editor für `CALL sp_…` mit Ausgabefenster |
| `agb.html`, `datenschutz.html` | AGB und Datenschutzerklärung (Mustertexte, keine Rechtsberatung) |
| `css/style.css` | Farben (oben unter `:root`), Schriften, Abstände, Formulare, Smartphone-Ansicht |
| `js/script.js` | Produkte laden und anzeigen, Filter, Ernährungsplan und "Meine Pläne", Warenkorb, Login-Ablauf, Bestellen |
| `assets/logo.png` | Shop-Logo |
| `api/shop/products.php` | Liefert alle Produkte aus der Datenbank (ohne Login) |
| `api/konto/register.php` | Registrierung: Eingaben prüfen, Passwort hashen, User + Warenkorb anlegen |
| `api/konto/login.php` | Login: Passwort prüfen, Session starten, Eintrag in `login_log` |
| `api/konto/logout.php` | Session beenden |
| `api/konto/session.php` | Gibt zurück, ob und wer eingeloggt ist (beim Laden der Seite) |
| `api/shop/cart.php` | Warenkorb laden, Produkt hinzufügen, Menge ändern, entfernen, Gast-Warenkorb übernehmen |
| `api/shop/order.php` | Bestellung prüfen und speichern (Gast oder eingeloggt), Newsletter-Anmeldung |
| `api/shop/orders.php` | Bestellungen des eingeloggten Users |
| `api/ernaehrungsplan/diet_plan.php` | Liste der Krankheiten/Kategorien; Ernährungsplan für eine oder mehrere Krankheiten + Tier mit passenden Produkt-IDs und Hinweisen zu Kombinationen (ohne Login) |
| `api/ernaehrungsplan/saved_plans.php` | "Meine Pläne": Pläne des eingeloggten Kunden laden, speichern (`save`), löschen (`delete`) |
| `api/admin/admin_login.php` | Admin-Login für die Datenbankverwaltung: prüft Passwort und Rolle `admin`, setzt den Admin-Zugang in der Session; `logout` beendet ihn |
| `api/admin/admin_db.php` | Nur für Admins: Tabellen und Zeilen lesen (GET), Zeilen, Tabellen und Spalten ändern (POST mit CSRF-Token) |
| `api/admin/sql_editor.php` | Nur für Admins: Liste der Prozeduren `sp_…` (GET), genau einen `CALL`-Befehl ausführen und alle Ergebnisse zurückgeben (POST mit CSRF-Token) |
| `includes/config.php` | PDO-Verbindung, Session-Einstellungen, gemeinsame Hilfsfunktionen |
| `includes/config.local.example.php` | Vorlage für die Datenbank-Zugangsdaten |
| `includes/config.local.php` | Eigene Zugangsdaten (nicht in Git, aus der Vorlage erstellen) |
| `.htaccess` | Sperrt `.git`, `.gitignore`, `.md`-Dateien und die VS-Code-Datei für den Browser |
| `includes/.htaccess`, `database/.htaccess` | Sperren den jeweiligen Ordner für den Browser |
| `database/schema.sql` | Datenbank, alle Tabellen und Produkte (Neuinstallation) |
| `database/update_orders.sql` | Nur die Bestell- und Newsletter-Tabellen (für eine bestehende Datenbank) |
| `database/update_ernaehrungsplan.sql` | Nur die Ernährungsplan-Tabellen, gespeicherte Pläne und Diät-Produkte (für eine bestehende Datenbank) |
| `database/update_admin.sql` | Nur die Spalte `users.role` für die Admin-Rolle (für eine bestehende Datenbank) |
| `database/update_utf8mb4.sql` | Stellt alle Tabellen auf `utf8mb4` um und trägt die Symbole der Krankheiten neu ein (wenn sie als `?` erscheinen) |
| `database/procedures.sql` | 25 Stored Procedures (Produkte, Registrieren, Login, Warenkorb, Bestellen auch als Gast, Meine Bestellungen, Ernährungsplan, Meine Pläne, Umsatz pro Produkt, Rolle ändern); in Workbench zum Ausprobieren, bei alwaysdata ruft die Website sie auf (`DB_PROCEDURES = true`) |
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
ohne Konto anmelden können.

```mermaid
erDiagram
  users ||--o{ login_log : "meldet sich an"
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
```

### Tabellen

| Tabelle | Zweck |
|---|---|
| `users` | `user_id`, `name`, `email` (UNIQUE), `password_hash`, `role` (`kunde` oder `admin`, Standard `kunde`), `registered_at` |
| `login_log` | Erfolgreiche Logins: `user_id`, `login_at`, `ip_address` |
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

Kardinalitäten:
- `users` → `login_log`: **1 : N**
- `users` → `carts`: **1 : 1** (UNIQUE auf `carts.user_id`)
- `carts` ↔ `products`: **N : M**, aufgelöst über `cart_items`
- `users` → `orders`: **1 : N**, optional (Gastbestellungen haben keinen User)
- `orders` ↔ `products`: **N : M**, aufgelöst über `order_items`
- `conditions` → `plan_steps`: **1 : N**
- `conditions` ↔ `products`: **N : M**, aufgelöst über `product_conditions`
- `conditions` ↔ `conditions`: **N : M**, Hinweise zu Kombinationen über `combination_notes`
- `users` → `saved_plans`: **1 : N**
- `saved_plans` ↔ `conditions`: **N : M**, aufgelöst über `saved_plan_conditions` (ein Tier kann mehrere Krankheiten haben)

### Löschregeln

**Die Regeln gelten automatisch.** Man muss nichts konfigurieren. Sie stehen
als `ON DELETE …` direkt in den Fremdschlüsseln der Tabellen (`schema.sql`,
`update_orders.sql`, `update_ernaehrungsplan.sql`). Sobald die Datei importiert ist, setzt MariaDB sie bei
jedem Löschen selbst durch, egal ob in phpMyAdmin, MySQL Workbench oder per
SQL-Befehl.

**Sie reagieren nur, wenn jemand etwas löscht.** Von selbst wird nie etwas
gelöscht, und auch die Website löscht weder Benutzer noch Produkte.

| Fremdschlüssel | Regel | Bedeutung |
|---|---|---|
| `login_log.user_id`, `carts.user_id` | `CASCADE` | User gelöscht → Login-Protokoll und Warenkorb werden mitgelöscht |
| `cart_items.cart_id`, `cart_items.product_id` | `CASCADE` | Warenkorb oder Produkt gelöscht → Positionen im Warenkorb werden mitgelöscht |
| `order_items.order_id` | `CASCADE` | Bestellung gelöscht → ihre Positionen werden mitgelöscht |
| `plan_steps.condition_id` | `CASCADE` | Kategorie gelöscht → ihre Plan-Schritte werden mitgelöscht |
| `product_conditions.product_id`, `product_conditions.condition_id` | `CASCADE` | Produkt oder Kategorie gelöscht → nur die Zuordnung verschwindet |
| `saved_plans.user_id` | `CASCADE` | User gelöscht → seine gespeicherten Pläne werden mitgelöscht |
| `saved_plan_conditions.plan_id`, `saved_plan_conditions.condition_id` | `CASCADE` | Plan gelöscht → seine Krankheiten-Zuordnung wird mitgelöscht; Kategorie gelöscht → sie verschwindet aus den Plänen |
| `combination_notes.condition_a`, `combination_notes.condition_b` | `CASCADE` | Kategorie gelöscht → ihre Hinweise zu Kombinationen werden mitgelöscht |
| `orders.user_id` | `SET NULL` | User gelöscht → seine Bestellungen **bleiben**, nur `user_id` wird leer (Aufbewahrungspflicht für Geschäftsunterlagen) |
| `order_items.product_id` | `RESTRICT` | Ein Produkt, das schon bestellt wurde, **kann nicht gelöscht werden**. Die Datenbank lehnt das Löschen mit einer Fehlermeldung ab. |

Beispiele in phpMyAdmin:

| Du löschst … | Was automatisch passiert |
|---|---|
| einen Benutzer | Warenkorb und Login-Protokoll werden mitgelöscht. Seine Bestellungen bleiben, nur `user_id` wird leer. |
| eine Bestellung | Ihre Positionen in `order_items` werden mitgelöscht. |
| ein Produkt, das schon bestellt wurde | Die Datenbank verweigert das Löschen (Fehler #1451). |
| ein Produkt, das nie bestellt wurde | Es wird gelöscht, auch aus allen Warenkörben. |

Die Regeln ansehen: in phpMyAdmin eine Tabelle öffnen (z. B. `order_items`)
→ *Struktur* → *Beziehungsansicht*.

Ausserdem speichert `order_items` Name und Preis zum Bestellzeitpunkt. Ändert
sich später der Produktpreis, bleibt die alte Bestellung korrekt.

### SQL-Dateien

| Datei | Wofür | Behalten? |
|---|---|---|
| `database/schema.sql` | Datenbank **komplett neu** aufsetzen (anderer PC, Lehrperson, alles zurücksetzen). Enthält alle 14 Tabellen, die Produkte und die Ernährungspläne. **Löscht vorhandene Daten.** | **Ja, unbedingt.** Ohne sie lässt sich die Datenbank nicht neu aufbauen. |
| `database/update_orders.sql` | Eine **bestehende** Datenbank um `orders`, `order_items` und `newsletter` ergänzen. Andere Daten bleiben erhalten. Zweimal importieren schadet nicht. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
| `database/update_ernaehrungsplan.sql` | Eine **bestehende** Datenbank um `conditions`, `plan_steps`, `product_conditions`, `combination_notes`, `saved_plans`, `saved_plan_conditions` und die Diät-Produkte 9 bis 22 ergänzen. Andere Daten bleiben erhalten. Zweimal importieren schadet nicht. | Nur einmal pro Datenbank nötig, darf aber bleiben. |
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
geführt. Im Header öffnet "Meine Pläne" die gespeicherten Pläne zum Anzeigen
oder Löschen. Der Hinweis, dass der Plan keine
tierärztliche Beratung ersetzt und man die Tierarztpraxis kontaktieren soll,
steht immer sichtbar über dem Formular und unter jedem Plan.

**Meine Bestellungen:** Eingeloggte User sehen im Header den Knopf
"Bestellungen" mit allen früheren Bestellungen (`orders.php`).

### Warenkorb-API (`api/shop/cart.php`)

| Anfrage | Wirkung |
|---|---|
| `GET api/shop/cart.php` | Warenkorb laden |
| `POST {"action":"add","product_id":1,"quantity":1}` | Hinzufügen (`quantity` optional) |
| `POST {"action":"change","product_id":1,"delta":-1}` | Menge ändern, bei 0 entfernen |
| `POST {"action":"remove","product_id":1}` | Entfernen |
| `POST {"action":"merge","items":{"1":2,"3":1}}` | Gast-Warenkorb übernehmen |

Antwort: `{"items": {"1": 2, "3": 1}}` (Produkt-ID → Menge) oder
`{"error": "..."}` mit HTTP-Fehlercode (z. B. 401, wenn nicht eingeloggt).

---

## Sicherheit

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
- **Datenbankverwaltung nur für Admins:** Der Knopf *⚙ Admin* ist für alle
  sichtbar, führt aber zuerst zum Admin-Login (`api/admin/admin_login.php`). Der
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
- Die 14 Tabellen des Shops und ihre Spalten können dort nicht gelöscht
  werden. Der Passwort-Hash wird nicht angezeigt, neue Benutzer entstehen nur
  über die Registrierung. Ein Admin kann sich nicht selbst die Rolle
  wegnehmen oder das eigene Konto löschen (sonst wäre niemand mehr Admin).

---

## Bearbeiten

- **Produkte ändern:** nur in der Datenbank. In phpMyAdmin `tierfutter_shop`
  → `products` → bei der Zeile *Bearbeiten* (oder *Einfügen* für ein neues
  Produkt). Danach die Website neu laden (F5), die Änderung ist sofort da.
  - `animal`, `food_type`, `special` und `taste` genau wie im Filter-Dropdown
    von `index.html` schreiben (z. B. `Hund`, `Nassfutter`), sonst findet der
    Filter das Produkt nicht. Neue Werte zusätzlich als `<option>` in
    `index.html` eintragen.
  - `description` ist die Textzeile unter dem Produktnamen.
  - Änderungen in phpMyAdmin stehen nicht in `schema.sql`. Wer sie behalten
    will, trägt sie dort auch ein. Ein neuer Import setzt sonst alle
    Produkte auf den Stand von `schema.sql` zurück.
- **Im Browser (Admin):** Im Header *⚙ Admin* klicken und im Admin-Login mit
  einem Admin-Konto anmelden.
  Links eine Tabelle anklicken: Zeilen hinzufügen, bearbeiten, löschen;
  Spalten ergänzen; mit *+ Neue Tabelle* eigene Tabellen anlegen (die Spalte
  `id` entsteht automatisch). Eigene Tabellen lassen sich wieder löschen,
  dafür muss man den Namen eintippen. Leeres Feld = `NULL` bzw. Standardwert.
  Weitere Admins: in `users` bei `role` den Wert `admin` wählen.
  **Admins im Projekt:** Quang, Aiyana und Dmitri (das Projektteam). Gesetzt wird
  die Rolle über die E-Mail-Adresse des Kontos, siehe Ende von
  `database/update_admin.sql`, oder im SQL-Editor mit `CALL sp_rolle_aendern(<user_id>, 'admin');`.
- **Farben:** oben in `css/style.css` unter `:root`
- **Adresse und E-Mail:** im Footer von `index.html`
- **Einrückung:** HTML, CSS, JavaScript und PHP mit zwei Leerzeichen.
  Einige produktspezifische Farben und Abstände stehen direkt im HTML
  beziehungsweise in den JavaScript-Vorlagen als `style`-Attribute.

---

## Testen

1. Als Gast zwei Produkte in den Warenkorb legen.
2. Registrieren: Im Header steht "Hallo, Name", der Warenkorb ist übernommen.
3. Menge im Warenkorb ändern, Seite neu laden: Der Login und der Warenkorb bleiben.
4. Logout: Warenkorb ist leer. Wieder einloggen: Der Warenkorb ist wieder da.
5. Mit falschem Passwort einloggen: "E-Mail oder Passwort ist falsch."
6. In phpMyAdmin prüfen: `users`, `carts`, `login_log`, `cart_items` sind gefüllt.
7. In phpMyAdmin den Preis eines Produkts ändern, Website neu laden: Der neue Preis erscheint.
8. Als Gast bestellen, ohne AGB-Häkchen: Bestellen ist nicht möglich. Mit
   Häkchen: "Danke … Bestellung Nr. …", der Warenkorb ist leer.
9. Eingeloggt bestellen, danach "Bestellungen" im Header öffnen: Die Bestellung erscheint.
10. In phpMyAdmin prüfen: `orders`, `order_items` und (mit Häkchen) `newsletter` sind gefüllt.
11. Ernährungsplan: Katze + Übergewicht → Plan mit "Katzen niemals hungern lassen" und dem Produkt "Leicht & Fit" (Katze). Hund + Diabetes → Futter-Zeile nur für Hunde. Ein Produkt aus dem Plan in den Warenkorb legen.
12. Katze + Chronische Nierenerkrankung + Diabetes wählen → Hinweis "Mehrere Krankheiten" mit Text zu Niere + Diabetes, zwei Abschnitte und ein gemeinsamer Bereich "Empfohlene Produkte".
13. Als Gast "Einloggen und Plan speichern" → Login. Eingeloggt "Plan speichern", dann im Header "Meine Pläne": Plan anzeigen und löschen.
14. Knopf *⚙ Admin*: Admin-Login erscheint (auch wenn man im Shop schon eingeloggt ist). Mit Kundenkonto: "Dieses Konto hat keine Admin-Rechte." Mit Admin-Konto: Tabelle `lieferanten` mit Spalte `firma` (Text) erstellen, eine Zeile einfügen, bearbeiten, löschen, Tabelle wieder löschen. `products` kann nicht gelöscht werden, die Spalte `price` auch nicht.

## Stored Procedures

`database/procedures.sql` legt 25 gespeicherte Prozeduren an. Sie machen
dasselbe wie die PHP-Dateien, laufen aber direkt in der Datenbank. Die ersten
10 sind die wichtigsten Abläufe zum Zeigen, die weiteren 14 braucht die
Website zusätzlich, wenn sie mit `DB_PROCEDURES = true` läuft (alwaysdata).
`sp_rolle_aendern` ist für Admins im SQL-Editor gedacht.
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
```

| Prozedur | Aufgabe |
|---|---|
| `sp_produkte_filtern(tier, futterart)` | Produkte filtern, `NULL` = alle |
| `sp_benutzer_registrieren(name, email, hash, OUT id)` | User und Warenkorb in einer Transaktion anlegen |
| `sp_login_protokollieren(user_id, ip)` | Eintrag in `login_log` |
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

Fehler meldet eine Prozedur mit `SIGNAL` (z. B. „Der Warenkorb ist leer.“),
Transaktionen werden bei einem Fehler mit `ROLLBACK` zurückgesetzt.
Ob die Website die Prozeduren aufruft, entscheidet `DB_PROCEDURES` in
`includes/config.local.php` (siehe *Online stellen mit Stored Procedures*).
InfinityFree erlaubt keine Stored Procedures: dort `procedures.sql` nicht
importieren und `DB_PROCEDURES` weglassen. Getestet mit MySQL 8 (Workbench)
und MariaDB 10.11.

### SQL-Editor im Admin-Bereich

In `admin.html` öffnet der Knopf *▶ SQL-Editor (CALL)* ein Eingabefenster und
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

Auf InfinityFree gibt es keine Prozeduren: Der Editor zeigt dann einen
Hinweis statt der Liste. Sind die Prozeduren importiert, aber
`DB_PROCEDURES` ist nicht `true`, funktioniert der Editor trotzdem (mit
Hinweis, dass die Website selbst sie nicht nutzt).

## Entscheidungen im Projektverlauf

Wichtige Entscheidungen, damit man nachvollziehen kann, warum das Projekt so
aufgebaut ist:

| Thema | Entscheidung | Grund |
|---|---|---|
| Warenkorb vor dem Login | Als Gast im Browser (`localStorage`), beim Login oder bei der Registrierung in die Datenbank übernommen | `carts` braucht einen User. So geht der Gast-Warenkorb trotzdem nicht verloren. |
| Ein Warenkorb pro User | Wird bei der Registrierung angelegt, beim Login nötigenfalls nachgeholt | Erfüllt die 1 : 1-Beziehung `users` – `carts` |
| Produkte | Zuerst fest in `script.js`, dann in die Datenbank verschoben (`products.php`) | Preise und Namen nur an einer Stelle ändern, in phpMyAdmin |
| `schema.sql` | Fehlte zu Beginn und wurde nach dem geplanten Datenmodell neu erstellt, danach um Produkt- und Bestelltabellen erweitert | Eine Datei, mit der sich die ganze Datenbank aufbauen lässt |
| Bestellen | Auch als Gast möglich, mit Kontaktdaten, Lieferadresse, Pflicht-Zustimmung zu AGB und Datenschutz, Newsletter freiwillig | Realistischer Ablauf eines Online-Shops |
| Zahlung | Nur die Zahlungsart wird gespeichert, keine Kartendaten | Kartendaten dürfen nur zertifizierte Zahlungsanbieter verarbeiten (PCI DSS) |
| Löschregeln | Standard `CASCADE`, Ausnahmen `SET NULL` (Bestellungen bleiben) und `RESTRICT` (bestellte Produkte) | Bestellungen sind Geschäftsunterlagen und müssen erhalten bleiben |
| Ordnerstruktur | Dateien nach Aufgabe sortiert (`api/`, `includes/`, `database/` …), nicht öffentliche Ordner gesperrt | Übersicht und Sicherheit |
| API-Unterordner (2026-11-27) | Die 12 PHP-Dateien in `api/` nach Thema aufgeteilt: `konto/`, `shop/`, `ernaehrungsplan/`, `admin/` | Man findet eine Datei schneller und sieht sofort, wozu sie gehört |
| Stored Procedures (2026-11-27) | Abläufe zusätzlich als Prozeduren in `database/procedures.sql`; PHP ruft sie nicht auf, sondern nutzt weiter Prepared Statements | InfinityFree erlaubt auf dem Gratis-Hosting keine Stored Procedures, die Live-Seite muss trotzdem laufen |
| Umzug zu alwaysdata (2026-11-27) | Schalter `DB_PROCEDURES` in `config.local.php`: `true` = PHP ruft die Prozeduren mit `CALL` auf, sonst Prepared Statements wie bisher. Kein eigener Branch. | alwaysdata erlaubt Prozeduren. Mit dem Schalter läuft derselbe Code bei beiden Anbietern, InfinityFree muss nichts ändern, und Fehler müssen nicht in zwei Versionen behoben werden. |
| Ernährungsplan | Pläne in der Datenbank (`conditions`, `plan_steps`), Produkte über `product_conditions` verknüpft, neuer Wert `Diät` im Spezialfutter-Filter | Pläne und Zuordnungen lassen sich in phpMyAdmin ändern, ohne Code anzupassen. Unterschiede zwischen Hund und Katze (z. B. Diabetes) über `plan_steps.animal`. |
| Ernährungsplan für Kunden | Bereich nach oben verschoben, Auswahl mit Kacheln statt Dropdowns, Pläne im Konto speicherbar | Kunden sollen den Plan selbst finden, übersichtlich auswählen und später wieder öffnen können |
| Mehrere Krankheiten | Mehrfachauswahl, pro Krankheit ein Abschnitt, empfohlene Produkte in einem gemeinsamen Bereich (ohne Doppelte, mit "Passt zu"), Hinweise zu Kombinationen in `combination_notes`, gespeicherte Pläne über `saved_plan_conditions` (N : M) | Ein Tier kann mehrere Krankheiten haben. Ein automatisch gemischter Plan wäre medizinisch nicht sicher, darum entscheidet die Tierarztpraxis, was Vorrang hat. |
| Bestehende Produkte im Plan | Nur dort zugeordnet, wo sie passen (Senior-Futter bei Gelenkproblemen), für alle Kategorien zusätzlich neue Diät-Produkte | «Getreidefrei» ist z. B. nicht automatisch für Allergiker geeignet |
| Zugangsdaten | In `includes/config.local.php`, nicht in Git | Passwörter gehören nicht in ein öffentliches Repository |
| Datenbankverwaltung | Eigene Seite `admin.html` mit Rolle `admin` in `users`, Änderungen über feste Aktionen (Zeilen, Tabellen, Spalten) statt freiem SQL-Feld; Shop-Tabellen geschützt | Admins sollen ohne phpMyAdmin arbeiten können. Ein freies SQL-Feld könnte mit einem Tippfehler den ganzen Shop löschen. |
| SQL-Editor (2026-11-27) | Im Admin-Bereich ein Eingabe- und Ausgabefenster, aber nur für `CALL` von Prozeduren `sp_…`; der Server zerlegt den Befehl und setzt Werte über Platzhalter ein | Prozeduren sollen sich auf der Website vorführen lassen. Ein freies SQL-Feld bleibt zu gefährlich (siehe Datenbankverwaltung), Prozeduren machen nur, was in `procedures.sql` festgelegt ist. |
| Hosting | Kostenlos bei InfinityFree, Upload über den Dateimanager, Datenbank mit angepasster `schema.sql` | Schulprojekt ohne Budget; PHP und MySQL wie lokal, kein Code-Umbau nötig. Auf Shared Hosting ist der Datenbankname vorgegeben, darum ohne `CREATE DATABASE`/`USE`. |

## Hinweise

- Schulprojekt: Produkte und Preise sind Beispiele. Bestellungen werden
  gespeichert, aber nicht geliefert und nicht bezahlt.
- AGB und Datenschutzerklärung sind Mustertexte und keine Rechtsberatung.
- Gewicht und Alter dienen nur der beispielhaften Produktauswahl, nicht als Fütterungsempfehlung.
- Die Ernährungspläne sind allgemeine Orientierung, keine Diagnose und keine
  tierärztliche Beratung. Die Diät-Produkte sind Beispielprodukte.
- Ohne Server (Datei direkt geöffnet) gibt es keine Produkte, weil sie aus
  der Datenbank kommen. Die Seite zeigt dann einen Hinweis, dass der Server fehlt.
