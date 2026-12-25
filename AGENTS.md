<!-- Kopie von CLAUDE.md für andere KI-Werkzeuge. Quelle ist CLAUDE.md. -->
# Tierfutter-Shop – Projektregeln
Schulprojekt: kleiner Webshop für Tierfutter (Floki Hunde und Katze GmbH) mit Login, Warenkorb, Bestellung, Ernährungsplan, Support und Admin-Bereich. HTML/CSS/JS ohne Build, PHP 8 + PDO, MariaDB mit Stored Procedures; live nur bei **alwaysdata**: https://tierfutter-shop.alwaysdata.net

> **Neue Sitzung: zuerst `STAND.md` lesen**, vor Änderungen `ENTSCHEIDE.md`. Grosse Dateien (README.md, script.js) nur ausschnittweise.
> Jeden Wunsch / Fehler / Entscheid **sofort** in `STAND.md`; Erledigtes dort rausnehmen → `verlauf.md`.
> **Die .md-Dateien beschreiben nur den aktuellen Stand** (Regel seit 12.12.2026). Was nicht mehr gilt (alte Anbieter, alte Umgebung, überholte Anleitungen), wird gelöscht, nicht als „früher“ stehen gelassen.

## Aufbau
- `STAND.md` = Stand + **einzige** Offen-Liste · `ENTSCHEIDE.md` = geltende Entscheide des Nutzers (Datum · Entscheid · Grund)
- `verlauf.md` = was wann gemacht wurde · `archiv/` = Sicherungen + Altes · `docs/` = Konzept, Optik-Prüfer
- `README.md` = grosse Projektdoku (Datenmodell, Ablauf, Sicherheit) – mit dem Code synchron halten
- Website: `index.html`, `admin.html`, `agb.html`, `datenschutz.html`, `css/`, `js/`, `assets/`, `api/` (konto, shop, ernaehrungsplan, support, admin)
- Gesperrt (per `.htaccess`): `includes/` (config.php, support.php, config.local.php), `database/` (SQL-Skripte, procedures.sql)
- Lokal, nicht in git: `Abgabe/` (Bericht, Präsentation), `online-upload-alwaysdata/` (Upload-Paket mit Zugangsdaten)

## Befehle
- PHP prüfen: `for f in api/*/*.php includes/*.php; do /c/Users/qhuyn/tools/php83/php.exe -l "$f"; done` (PHP 8.3 portable, nicht im PATH)
- Testen: Kopie + Test-DB, `php -S 127.0.0.1:8080 -t <kopie>` (Ablauf unten unter „Running and checking“, README „Testen“)
- Datenbank lokal: MySQL Workbench, SQL-Datei öffnen, Blitz-Symbol. Nie `schema.sql` in die echte DB (löscht Benutzer und Bestellungen).
- Ausliefern: im Upload-Paket `online-upload-alwaysdata/` (Übersicht `LIESMICH.md`) einen Ordner `1_naechstes-update/<JJJJ-MM-TT-thema>/` anlegen (nur geänderte Dateien in `www/`, Online-SQL ohne `USE`, `ANLEITUNG.md`) und `2_neuinstallation/` (ganze Website, `1_datenbank-import.sql`, `2_procedures-online.sql`) auf den neuen Stand bringen; eingespielte Updates nach `3_schon-eingespielt/`. Nutzer lädt mit FileZilla nach `www/` hoch; SQL in phpMyAdmin (phpmyadmin.alwaysdata.com).
- Optik prüfen: Agent `.claude/agents/optik-pruefer.md`, Werkzeug und Befehle in `docs/optik-pruefer.md`.

## Arbeitsweise (immer)
1. Vor jeder Änderung sichern: git-Commit auf einem Branch `claude/<thema>` reicht.
2. Selbst testen (php -l, Testserver mit Test-DB, echter Klick im Browser), bevor „fertig“ gemeldet wird.
3. Danach CLAUDE.md, README.md, STAND.md und verlauf.md aktualisieren – Veraltetes dabei entfernen.
4. Branch pushen und **selbst auf main mergen und pushen** (Erlaubnis des Nutzers, Regel seit 12.12.2026). Git im lokalen Ordner erreicht GitHub direkt; `gh` ist nicht installiert, darum `git merge --no-ff` + `git push origin main` statt Pull Request. Sind Tests rot: nicht mergen, sondern melden.
5. Jede neue Funktion / jeder neue Knopf bekommt eine Schritt-für-Schritt-Erklärung für den Nutzer (auf Deutsch, für Workbench / alwaysdata mit FileZilla und phpMyAdmin).
5b. Bei sichtbaren Änderungen den Optik-Prüfer laufen lassen (Agent `.claude/agents/optik-pruefer.md`): klickt wie ein Mensch alles an, findet und repariert optische Fehler.
6. Bei jedem Feature fragen: „Was passiert, wenn genau dieses Teil ausfällt?“ (z. B. Datenbank weg, Prozedur fehlt, Gast statt Login)
7. Umlaute und Zeilenenden erhalten (unter Windows nicht mit PowerShell Get-/Set-Content). Schweizer „ss“ statt „ß“.

## Tabu
- Geheimnisse (Passwörter, `includes/config.local.php`, Upload-Paket mit Zugangsdaten) nie in Doku, Chat oder git. Konten/Logins macht der Nutzer selbst.
- Nichts löschen, ohne zu fragen – lieber nach `archiv/`. (Veraltete Textstellen in .md-Dateien dürfen weg.)
- Nie `config.local.php` auf dem Server überschreiben lassen, nie `www/www` verschachteln.
- Keine MariaDB-only-SQL (`ADD COLUMN IF NOT EXISTS`): alles muss auch auf MySQL 8 laufen (lokal Workbench).
- Kein freies SQL-Feld im Admin; der SQL-Editor erlaubt nur `CALL sp_…`.

---

# Technische Anleitung

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

German-language school project: a small pet-food web shop (Tierfutter-Shop, Bargen SH) with registration, login, cart and checkout. Plain HTML/CSS/JS frontend, PHP 8 + PDO backend, MariaDB on alwaysdata with stored procedures. No framework, no build step, no package manager, no automated test suite. The user communicates in German; UI texts, code comments and `README.md` are German (Swiss spelling: "ss" instead of "ß"). `README.md` is the single project document (requirements, data model with Mermaid ER diagram, deletion rules, decisions) and must be kept in sync with code changes. All `.md` files describe only the current state; remove outdated information instead of keeping it as history (only `verlauf.md` is a log).

## Running and checking

- **Hosting: only alwaysdata** at https://tierfutter-shop.alwaysdata.net (free plan, PHP 8, MariaDB). Files go via FTP (FileZilla) to `www/`; the live DB is `<konto>_shop`, managed in phpMyAdmin at phpmyadmin.alwaysdata.com. The server's `config.local.php` sets `DB_PROCEDURES = true`. Locally the user only has MySQL Community Server 8 + MySQL Workbench (scripts run with the lightning icon), no local web server. Give instructions for that setup.
- Do not import `database/schema.sql` into the real database: it drops all tables and wipes users and orders.
- Testing pattern: copy the project to the scratchpad, point the copy's `includes/config.local.php` at a temporary database (`tierfutter_shop_tmp`), import a `sed`-renamed copy of `schema.sql` (and `procedures.sql`), serve the copy with `php -S 127.0.0.1:<port> -t <copy>`, exercise the API with `curl -H 'Content-Type: application/json'` and the UI in the browser, then drop the temp DB. Test with `DB_PROCEDURES = true` (live mode); when PHP with both branches changes, also with `false`. If testing against the real DB, use clearly fake accounts and delete only those rows afterwards. Native Windows binaries fail when the shell cwd path is too long; `cd /c/` first and pass paths as arguments. The live site cannot be reached from Claude's machine; the user checks it.
- Local test tools on the user's PC: portable PHP 8.3 in `C:\Users\qhuyn\tools\php83` (start with `-c <php.ini>` that sets `extension_dir` to its `ext` folder and enables `pdo_mysql`, `mbstring`). Test DB: portable MariaDB 11.4 zip from mariadb.org unpacked into the scratchpad (`mariadb-install-db.exe --datadir=… --port=3399`, then `mariadbd.exe --datadir=… --port=3399 --bind-address=127.0.0.1`; may be gone after a reboot, download again). In the copy's `config.local.php` use `DB_HOST = '127.0.0.1;port=3399'`. Run one server per mode (`DB_PROCEDURES` true/false) on different ports. Windows curl mangles umlauts in `-d` arguments: send JSON from a file with `--data-binary @file`. The Chrome window cannot be narrower than ~880 px: check phone widths with a page of `<iframe style="flex:none;width:390px">` frames on the test server. The user's own MySQL 8 server is not used for tests.

## Architecture

**Single page + JSON API.** `index.html` is the whole shop (dialogs for cart, auth, checkout, "Meine Bestellungen"); the header shows guests *Registrieren*/*Anmelden* (the auth dialog switches modes via `#authSwitch`; on phones only *Anmelden*), logged-in users an account menu (`#account`, `toggleAccountMenu()`/`runMenuItem()`, Escape/outside click/arrow keys) and always the cart button with count `#count`; `agb.html`/`datenschutz.html` are static legal pages. `js/script.js` talks to the backend only through `api(file, data)`, which prefixes `api/`, sends POST+JSON when `data` is given (GET otherwise) and throws `Error(json.error)` on non-2xx. Every file in `api/` returns JSON. Endpoints are grouped in subfolders `api/konto/` (register, login, logout, session), `api/shop/` (products, cart, order, orders), `api/ernaehrungsplan/` (diet_plan, saved_plans), `api/support/` (faq, tickets) and `api/admin/` (admin_db, admin_login, sql_editor, support); calls include the subfolder (`api('shop/cart.php')`) and each file requires `__DIR__ . '/../../includes/config.php'`.

**PHP bootstrap.** Each endpoint starts with `require __DIR__ . '/../../includes/config.php'`, which sets the JSON header, installs an exception handler (generic 500 message, details to error log), loads DB credentials from `includes/config.local.php` (gitignored; template `config.local.example.php`), opens `$pdo` (exceptions, no emulated prepares) and starts the session. Helpers there: `json_response()` (sends and exits), `read_json_post()` (rejects non-POST / non-JSON, which is the CSRF mitigation), `require_login()` (user id always from the session, never from the request), `log_in()` (regenerates session id, ensures the user's cart row exists, writes `login_log`).

**Products come from the database.** `api/shop/products.php` delivers all product rows; the frontend has no product list of its own. Filter dropdown values in `index.html` must match the stored `animal`/`food_type`/`special`/`taste` strings exactly. DB text is inserted into HTML via `esc()` in `script.js` (or `textContent`); keep doing that for any new DB-sourced output.

**Two cart modes.** Guests: `basket` object `{product_id: qty}` in `localStorage` key `tierfutter-cart`. Logged in: `cart_items` table via `api/shop/cart.php` (actions `add`/`change`/`remove`/`merge`, always answers with the full cart). On login/registration the guest cart is sent as `merge` and localStorage is cleared. Logged-in cart requests are serialized through `cartQueue` in `script.js`.

**Checkout.** `api/shop/order.php` works for guests and users. It validates everything server-side (including the mandatory AGB/Datenschutz booleans), then in one transaction reads the items (logged in: from `cart_items` `FOR UPDATE`; guest: ids/quantities from the request), takes names and prices from `products` (never from the request), computes the total in Rappen, inserts `orders` + `order_items` (name/price snapshot), clears the user's cart and inserts the optional `newsletter` opt-in. Only the payment method is stored, never card data.

**Diet plan.** `api/ernaehrungsplan/diet_plan.php` (GET) lists `conditions`; with `?condition_ids=1,4&animal=` (one or more conditions) it returns per condition icon, goal, `plan_steps` (animal NULL = both) and matching product ids from `product_conditions`, plus `combination_notes` for the selected pairs; `script.js` renders them with the shared `productCard()`. Logged-in customers save plans via `api/ernaehrungsplan/saved_plans.php` (tables `saved_plans` + `saved_plan_conditions`, only the selection is stored). The vet disclaimer ("Tierarztpraxis kontaktieren") must stay visible.

**Support.** Nav link `#support` and the section in `index.html`: FAQ from table `faq` via `api/support/faq.php` (`<details>`), form `#supportForm` → `api/support/tickets.php` `create` (guests allowed; logged in, name/email come from the session and an own `order_id` may be attached; honeypot field `website` must be empty; max 5 new tickets per hour per user or IP). Account-menu item *Meine Support-Anfragen* (`#ticketsBtn`, dialog `#tickets`) lists own tickets with messages (GET, login) and posts `reply`. Unread replies: `support_tickets.customer_unread` is set to 1 by a support message and 0 by a customer message or `POST {action:"read"}` (sent by `openTickets()` when a listed ticket is unread); `GET ?unread=1` returns the count shown as `#ticketsCount` and the dot `#accountDot` (loaded in `showUser()` and on `visibilitychange`; on errors it just stays hidden). Live DBs get the column from `database/update_support_ungelesen.sql`. Admins use *✉ Support* in `admin.html` (`#supportView`, `api/admin/support.php`: GET list/`?ticket_id=`, POST `reply`/`status` with CSRF). Status changes automatically: support reply on `offen` → `in Bearbeitung`, customer message on `erledigt` → `offen`. Shared rules (categories, statuses, limits, `support_add_message()`, `support_errors()` for readable messages when tables/procedures are missing) live in `includes/support.php`; `SUPPORT_CATEGORIES`/`SUPPORT_STATUS` match the CHECK constraints. No e-mails are sent; guests get answered via the mailto link in the admin view.

**Cache busting.** `index.html` loads `style.css`/`script.js` with `?v=N`; bump it after CSS/JS changes. Same for `admin.html` (`admin.css`/`admin.js?v=N`) and the two links `admin.html?v=N` in `index.html` (account menu `#adminBtn` and footer): bump both together with admin.js, otherwise browsers keep showing an old cached admin page.

**Admin DB management.** `admin.html` + `js/admin.js` + `css/admin.css` talk only to `api/admin/admin_db.php` (GET `action=tables|table`, POST `insert|update|delete|create_table|drop_table|add_column|drop_column`). Access requires a separate admin login on `admin.html` (`api/admin/admin_login.php` checks password + `users.role = 'admin'` and sets `$_SESSION['admin_ok']`; a shop login alone is not enough; the footer link *Admin* is visible to everyone, the account-menu entry `#adminBtn` only for `user.admin`) and the role is re-read from the DB on every request via `require_admin()` in `includes/config.php`; POSTs also need the session CSRF token in header `X-CSRF-Token` (`csrf_token()`/`check_csrf()`). Identifiers are never taken raw from the request: existing tables/columns are looked up in `information_schema`, new names must match `^[a-z][a-z0-9_]{0,63}$`, column types come from `COLUMN_TYPES`. `CORE_TABLES` in `admin_db.php` lists the shop's tables and columns, which cannot be dropped there – keep it in sync with `schema.sql`. `users.password_hash` is hidden; `session.php`/`login.php` also return `user.admin`. Admins: Quang, Aiyana, Dmitri (project team). The SQL editor (`#sqlView` in `admin.html`, button *▶ SQL-Editor (CALL)*) talks to `api/admin/sql_editor.php`: GET lists `sp_%` procedures with parameters from `information_schema`; POST `{sql}` (admin + CSRF) accepts exactly one `CALL sp_name(...)`, parses the arguments itself (numbers, quoted strings, NULL/TRUE/FALSE, `@var` for OUT params) and re-builds the call with `?` placeholders, never executing the raw text; it returns every result set (plus OUT variables), masks `password_hash`, caps at 500 rows, and reports DB/`SIGNAL` errors readably. Special cases in `sql_editor.php`: `sp_passwort_aendern(id, 'klartext')` is hashed with `password_hash()` first (8–72 chars, an existing bcrypt hash passes unchanged, the value is masked in the response); `sp_rolle_aendern` refuses demoting the logged-in admin (the procedure itself refuses other roles, unknown users and demoting the last admin).

**Data model** (`database/schema.sql`, 17 tables): `users`, `login_log`, `carts` (UNIQUE `user_id`, 1:1), `cart_items`, `products`, `orders` (`user_id` NULL for guests), `order_items`, `newsletter` (standalone), plus the diet-plan tables and `support_tickets`, `support_messages`, `faq`. FKs are `ON DELETE CASCADE` except `orders.user_id`, `support_tickets.user_id`/`order_id` and `support_messages.author_id` → `SET NULL` and `order_items.product_id` → `RESTRICT`; these exceptions are deliberate and documented in the README.

## Things that must stay in sync

- `orders`, `order_items`, `newsletter` are defined twice: in `database/schema.sql` (full rebuild) and `database/update_orders.sql` (adds them to an existing DB with `CREATE TABLE IF NOT EXISTS`). Change both. Same for `conditions`, `plan_steps`, `product_conditions`, `combination_notes`, `saved_plans`, `saved_plan_conditions` and the diet products 9–22, which are in `schema.sql` and `database/update_ernaehrungsplan.sql` (INSERT IGNORE with fixed ids; new `*.sql` files must be whitelisted in `.gitignore`). Same for `support_tickets`, `support_messages`, `faq` and the sample FAQ: `schema.sql` and `database/update_support.sql` (column `customer_unread` also via `update_support_ungelesen.sql` for existing DBs).
- Every `CREATE TABLE` sets `DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci` and scripts start with `SET NAMES utf8mb4` (a latin1 default turns the condition emojis into `?`; repair: `database/update_utf8mb4.sql`).
- SQL scripts must run on MySQL 8 (local Workbench) as well as MariaDB (alwaysdata): no MariaDB-only `ADD COLUMN IF NOT EXISTS` / `DROP ... IF EXISTS` in `ALTER TABLE`; check `information_schema` and run the statement via `PREPARE` (see `update_admin.sql`).
- `database/procedures.sql` holds 35 stored procedures (10 demo ones + 14 the API needs + `sp_rolle_aendern` for the admin SQL editor + 10 for support: `sp_faq_liste`, `sp_support_*`). The live site runs with `DB_PROCEDURES = true`: each endpoint's `if (USE_PROCEDURES)` branch calls them via `db_call()`/`db_var()` from `includes/config.php`. The prepared-statement branch is the fallback when the switch is `false`. Change both branches and the procedure together, and keep both modes returning the same JSON. `api/admin/admin_db.php` stays plain SQL. The online copy `2_procedures-online.sql` (in the upload package) is `procedures.sql` without `USE tierfutter_shop;` and the `tierfutter_shop.` prefix (alwaysdata DB names are `<konto>_shop`); regenerate it after changes.
- `users.role` is in `schema.sql` and `database/update_admin.sql`; `CORE_TABLES` in `api/admin/admin_db.php` must list every table/column of `schema.sql`.
- `MAX_QUANTITY` (99) in `includes/config.php` matches the `CHECK (quantity BETWEEN 1 AND 99)` constraints; `PAYMENT_METHODS` in `api/shop/order.php` matches `chk_orders_payment`.
- New publicly reachable files belong in the web folders (`api/`, `css/`, `js/`, `assets/`, root HTML). `includes/` and `database/` have `.htaccess` with `Require all denied`; the root `.htaccess` hides dotfiles (`.git`), `*.md`, `docs/`, `archiv/`, `tools/` and the workspace file.
- The README's file table, folder tree, ER diagram and "Projektstand" table describe the current code.

## Conventions

- 2-space indentation everywhere; JS mostly omits trailing semicolons on the last statement of a block, matching existing code.
- Section comments in upper case labels, e.g. `// WARENKORB: ...`, `// EINGABEN PRÜFEN`.
- All SQL via prepared statements or stored procedures with bound parameters; dynamic `IN (...)` lists build only the `?` placeholders.
- Git: branch `main`, remote `origin` = `github.com/Chillinglazy/tierfutter-shop`. The repo-local `user.email` is the GitHub noreply address on purpose (keeps the school e-mail private) – don't change it. `config.local.php` and `EER-Diagramm.png` are gitignored and must stay local.
