<?php
// Tierfutter-Shop – Datenbankverbindung, Session und Hilfsfunktionen.
// Wird von allen PHP-Endpunkten in api/ mit require eingebunden.

const MAX_QUANTITY = 99; // gleich wie CHECK in schema.sql
// HÖCHSTLÄNGEN wie in schema.sql (Registrierung, Support-Anfrage, Login). Oben, weil schon start_session()
// sie braucht (find_user beim Prüfen der Sitzung).
const NAME_MAX_LENGTH = 100;   // users.name, support_tickets.name
const EMAIL_MAX_LENGTH = 255;  // users.email, orders.email, support_tickets.email

// Alle Antworten sind JSON. Fehlerdetails nie an den Browser senden.
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff'); // Browser darf JSON nicht als HTML/Skript deuten
header_remove('X-Powered-By');             // PHP-Version nicht verraten
ini_set('display_errors', '0');
set_exception_handler(function (Throwable $e) {
  error_log((string) $e);
  json_response(['error' => 'Serverfehler. Bitte später erneut versuchen.'], 500);
});

// DATENBANK-ZUGANGSDATEN: stehen in config.local.php (nicht in Git).
// Vorlage: config.local.example.php (gleicher Ordner) kopieren und in config.local.php umbenennen.
if (!is_file(__DIR__ . '/config.local.php')) {
  json_response(['error' => 'config.local.php fehlt. Siehe README, Abschnitt Online stellen.'], 500);
}
require __DIR__ . '/config.local.php';

$pdo = new PDO(
  'mysql:host=' . DB_HOST . ';dbname=' . DB_NAME . ';charset=utf8mb4',
  DB_USER,
  DB_PASS,
  [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    PDO::ATTR_EMULATE_PREPARES => false,
  ]
);

// STORED PROCEDURES: Mit DB_PROCEDURES = true in config.local.php ruft die Website
// alle Abläufe mit CALL auf (database/procedures.sql muss importiert sein; so läuft es bei alwaysdata).
// Fehlt die Einstellung oder steht sie auf false, gelten als Notlösung die SQL-Befehle in PHP.
define('USE_PROCEDURES', defined('DB_PROCEDURES') && DB_PROCEDURES === true);

// LEERLAUF-ABMELDUNG: Wer so lange nichts macht, ist danach abgemeldet (Shop und Admin-Bereich).
// config.local.php darf den Wert überschreiben (nur für Tests, z. B. 3 Sekunden), darum erst nach dem require.
if (!defined('SESSION_IDLE_SECONDS')) define('SESSION_IDLE_SECONDS', 30 * 60);

// BAUSTEINE (nur Konstanten und Funktionen, gesperrt per includes/.htaccess). Immer alle laden:
// start_session() und log_in() unten brauchen sie, und privacy_cleanup() räumt auch die Anmelde-Bremse auf.
require __DIR__ . '/wartung_vorschau.php'; // Wartung an? + Vorschau-Schlüssel für Admins (auch beim Abmelden entziehen)
require __DIR__ . '/anmelde_bremse.php';   // Schutz vor Passwort-Raten
require __DIR__ . '/datenschutz.php';      // Löschfristen für IP-Adressen (benutzt die Anmelde-Bremse)

// START der Anfrage, Reihenfolge oben: JSON-Kopfzeilen → config.local.php → Datenbank → Bausteine → Session.
// Alles darunter sind nur Konstanten und Funktionen.
start_session($pdo);

// Prozedur aufrufen, z. B. db_call($pdo, 'sp_warenkorb_anzeigen(?)', [$userId]).
// Gibt alle Ergebnisse (Result Sets) als Liste zurück: [0] = erstes Ergebnis usw.
function db_call(PDO $pdo, string $call, array $params = []): array {
  $stmt = $pdo->prepare('CALL ' . $call);
  $stmt->execute($params);
  $sets = [];
  do {
    if ($stmt->columnCount() > 0) $sets[] = $stmt->fetchAll();
  } while ($stmt->nextRowset());
  $stmt->closeCursor();
  return $sets;
}

// OUT-Parameter einer Prozedur lesen, z. B. db_var($pdo, '@user_id').
function db_var(PDO $pdo, string $name): mixed {
  return $pdo->query('SELECT ' . $name)->fetchColumn();
}

// NACHEINANDER STATT GLEICHZEITIG: Für Grenzen, die zuerst in der Datenbank zählen und dann speichern (Support,
// „Passwort vergessen“). Sonst lesen viele gleichzeitige Anfragen denselben alten Stand und kommen alle durch.
// Die Datenbank gibt die Sperre am Ende der Anfrage frei (Verbindung zu). false = nach DB_SPERRE_SEKUNDEN immer
// noch besetzt, also viele Anfragen auf einmal. AUSFALL: Geht GET_LOCK nicht, läuft es ohne Sperre weiter (Log).
const DB_SPERRE_SEKUNDEN = 5;
function db_sperre(PDO $pdo, string $name): bool {
  try {
    $stmt = $pdo->prepare('SELECT GET_LOCK(?, ?)');
    $stmt->execute([db_sperre_name($name), DB_SPERRE_SEKUNDEN]);
    $antwort = $stmt->fetchColumn(); // 1 = erhalten, 0 = besetzt, NULL = Fehler
  } catch (PDOException $e) {
    error_log('Datenbank-Sperre fehlgeschlagen: ' . $e->getMessage());
    return true;
  }
  return $antwort === null || (int) $antwort === 1;
}

// Der Name gilt für den ganzen Datenbank-Server (bei alwaysdata geteilt) und darf höchstens 64 Zeichen haben
function db_sperre_name(string $name): string {
  return hash('sha256', DB_NAME . '|' . $name);
}

// Sperre von db_sperre() schon vor dem Ende der Anfrage freigeben: nötig, wenn danach noch eine lange Antwort
// folgt (wer sie absichtlich langsam liest, hielte die Sperre sonst fest).
function db_sperre_freigeben(PDO $pdo, string $name): void {
  try {
    $pdo->prepare('DO RELEASE_LOCK(?)')->execute([db_sperre_name($name)]);
  } catch (PDOException $e) {
    error_log('Datenbank-Sperre freigeben fehlgeschlagen: ' . $e->getMessage());
  }
}

// HTTPS erkannt? alwaysdata meldet es über HTTPS bzw. den Proxy-Header X-Forwarded-Proto.
function is_https(): bool {
  return (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
    || strtolower($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
}

// SESSION starten: Cookie nur für diese Seite, nicht per JavaScript lesbar, bei HTTPS nur verschlüsselt.
// strict_mode: Eine vom Browser erfundene Session-ID wird nicht übernommen (Schutz vor Session-Fixation).
// gc_maxlifetime: Der Server darf die Session nicht vor der Leerlauf-Grenze wegräumen.
function start_session(PDO $pdo): void {
  ini_set('session.use_strict_mode', '1');
  ini_set('session.use_only_cookies', '1');
  ini_set('session.gc_maxlifetime', (string) max(SESSION_IDLE_SECONDS, (int) ini_get('session.gc_maxlifetime')));
  session_set_cookie_params([
    'httponly' => true,
    'samesite' => 'Strict',
    'secure' => is_https(),
  ]);
  session_start();
  end_idle_session();
  end_session_after_password_change($pdo);
  vorschau_an_sitzung_binden();
}

// Angemeldet und länger als SESSION_IDLE_SECONDS keine Anfrage → abmelden (Daten der Session leeren,
// neue ID). Die Anfrage läuft dann als Gast weiter: require_login() antwortet 401, die Seite zeigt
// „Deine Anmeldung ist abgelaufen“. Der Warenkorb bleibt im Konto gespeichert.
function end_idle_session(): void {
  if (empty($_SESSION['user_id'])) return;
  $last = (int) ($_SESSION['last_activity'] ?? time());
  if (time() - $last > SESSION_IDLE_SECONDS) {
    $_SESSION = [];
    session_regenerate_id(true);
    return; // die Wartungs-Vorschau entzieht danach vorschau_an_sitzung_binden()
  }
  $_SESSION['last_activity'] = time();
}

// PASSWORT GEÄNDERT („Passwort vergessen“, SQL-Editor) oder Konto gelöscht: Alle Sitzungen, die mit dem alten
// Passwort angemeldet wurden, enden bei ihrer nächsten Anfrage (wie bei der Leerlauf-Abmeldung). So fliegt raus,
// wer eine Sitzung gestohlen hat oder am fremden Gerät angemeldet blieb. Ohne neue Tabelle: Die Sitzung merkt
// sich beim Login einen Fingerabdruck des Passwort-Hashes (password_stamp), jede Anfrage vergleicht ihn.
// Sitzungen von vor diesem Update haben noch keinen Fingerabdruck: Sie bekommen den aktuellen.
function end_session_after_password_change(PDO $pdo): void {
  if (empty($_SESSION['user_id'])) return;
  $stamp = password_stamp($pdo, (int) $_SESSION['user_id'], (string) ($_SESSION['email'] ?? ''));
  $_SESSION['password_stamp'] ??= $stamp;
  if ($stamp === '' || !hash_equals((string) $_SESSION['password_stamp'], $stamp)) {
    $_SESSION = [];
    session_regenerate_id(true);
  }
}

// Fingerabdruck (SHA-256) des Passwort-Hashes dieses Kontos; '' = Konto gibt es nicht mehr.
function password_stamp(PDO $pdo, int $userId, string $email): string {
  $user = find_user($pdo, $email);
  return $user && (int) $user['user_id'] === $userId ? hash('sha256', $user['password_hash']) : '';
}

// Antwort als JSON senden und Skript beenden.
function json_response(array $data, int $status = 200): never {
  http_response_code($status);
  echo json_encode($data, JSON_UNESCAPED_UNICODE);
  exit;
}

// Nur POST mit JSON-Inhalt annehmen (schützt zusätzlich vor fremden Formularen).
// Höchstgrösse: Die grösste echte Anfrage (Admin speichert eine TEXT-Spalte mit 64 KB) passt gut hinein,
// riesige Anfragen (Server lahmlegen) werden gar nicht erst gelesen.
const MAX_JSON_BYTES = 256 * 1024;
function read_json_post(): array {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_response(['error' => 'Nur POST erlaubt.'], 405);
  }
  if (!str_starts_with($_SERVER['CONTENT_TYPE'] ?? '', 'application/json')) {
    json_response(['error' => 'JSON erwartet.'], 415);
  }
  $body = file_get_contents('php://input', false, null, 0, MAX_JSON_BYTES + 1);
  if ((int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > MAX_JSON_BYTES || strlen((string) $body) > MAX_JSON_BYTES) {
    json_response(['error' => 'Die Anfrage ist zu gross.'], 413);
  }
  $data = json_decode((string) $body, true);
  return is_array($data) ? $data : [];
}

// WARENKORB-ZEILEN: So viele verschiedene Produkte nimmt der Server in einer Anfrage höchstens an
// (Gast-Bestellung, Warenkorb übernehmen). Schützt vor Anfragen mit Tausenden Zeilen.
const MAX_CART_LINES = 100;
const TOO_MANY_LINES = 'Zu viele verschiedene Produkte auf einmal (höchstens ' . MAX_CART_LINES . ').';

// Positionen {product_id: menge} aus der Anfrage: Liste oder leer; mehr als MAX_CART_LINES → 422
function cart_lines(mixed $items): array {
  $items = is_array($items) ? $items : [];
  if (count($items) > MAX_CART_LINES) {
    json_response(['error' => TOO_MANY_LINES], 422);
  }
  return $items;
}

// NAME UND E-MAIL PRÜFEN (Registrierung, Support-Anfrage), Höchstlängen oben.
const EMAIL_INVALID = 'Bitte eine gültige E-Mail-Adresse eingeben.';
// PASSWORT (Registrierung, Passwort vergessen, SQL-Editor): password_hash (bcrypt) berücksichtigt nur die
// ersten 72 Bytes. Darum zählt die Länge in Bytes: Umlaute (ä, é …) brauchen zwei, das sagt auch die Meldung.
const PASSWORD_MIN_LENGTH = 8;
const PASSWORD_MAX_LENGTH = 72;
const PASSWORD_INVALID = 'Das Passwort muss 8 bis 72 Zeichen lang sein (Umlaute wie ä zählen doppelt).';

function is_valid_password(string $password): bool {
  return strlen($password) >= PASSWORD_MIN_LENGTH && strlen($password) <= PASSWORD_MAX_LENGTH;
}

// Keine Steuerzeichen: FILTER_VALIDATE_EMAIL lässt in "…" z. B. einen Zeilenumbruch zu, der in der
// E-Mail-Kopfzeile To: eine fremde Zeile (Bcc: …) beginnen würde („Passwort vergessen“).
function is_valid_email(string $email): bool {
  return filter_var($email, FILTER_VALIDATE_EMAIL) !== false && strlen($email) <= EMAIL_MAX_LENGTH
    && !preg_match('/[\x00-\x1F\x7F]/', $email);
}

// Ungültig: Fehlermeldung senden (422) und Skript beenden.
function require_valid_name_and_email(string $name, string $email): void {
  if ($name === '' || mb_strlen($name) > NAME_MAX_LENGTH) {
    json_response(['error' => 'Bitte einen Namen mit höchstens ' . NAME_MAX_LENGTH . ' Zeichen eingeben.'], 422);
  }
  if (!is_valid_email($email)) {
    json_response(['error' => EMAIL_INVALID], 422);
  }
}

// User-ID immer aus der Session, nie aus dem Request.
function require_login(): int {
  if (empty($_SESSION['user_id'])) {
    json_response(['error' => 'Bitte zuerst einloggen.'], 401);
  }
  return (int) $_SESSION['user_id'];
}

// ANMELDUNG ABGELAUFEN: Der Browser schickt account = true, wenn er den Kunden als angemeldet anzeigt.
// Fehlt die Session inzwischen (z. B. nach langer Pause gelöscht), nicht still als Gast weitermachen
// (Bestellung wäre nicht im Konto, Warenkorb bliebe voll), sondern zum erneuten Anmelden auffordern.
const SESSION_EXPIRED_MESSAGE = 'Deine Anmeldung ist abgelaufen. Bitte melde dich wieder an, dein Warenkorb ist im Konto gespeichert.';
function require_session_if_account(array $data): void {
  if (($data['account'] ?? false) === true && empty($_SESSION['user_id'])) {
    json_response(['error' => SESSION_EXPIRED_MESSAGE], 401);
  }
}

// NUR VORHANDENE PRODUKTE: aus {product_id: menge} die Einträge weglassen, deren Produkt es nicht gibt
// (Gast-Bestellung, Warenkorb übernehmen). Eine Abfrage für alle Produkte statt einer pro Eintrag:
// Sonst hält eine lange Liste erfundener Nummern den Server sekundenlang auf (5000 Einträge ≈ 8 s).
function only_existing_products(PDO $pdo, array $items): array {
  if (!$items) return [];
  $rows = USE_PROCEDURES
    ? db_call($pdo, 'sp_produkte_filtern(NULL, NULL)')[0] ?? []
    : $pdo->query('SELECT product_id FROM products')->fetchAll();
  $exists = array_flip(array_map('intval', array_column($rows, 'product_id')));
  return array_filter($items, fn($id) => isset($exists[(int) $id]), ARRAY_FILTER_USE_KEY);
}

// Login durchführen: neue Session-ID, Leerlauf-Uhr starten, Warenkorb sicherstellen, Login protokollieren
// und dabei alte IP-Adressen entfernen (privacy_cleanup, Fristen in includes/datenschutz.php).
function log_in(PDO $pdo, int $userId, string $name, string $email): void {
  session_regenerate_id(true);
  unset($_SESSION['csrf']); // neues Token für die neue Session
  $_SESSION['user_id'] = $userId;
  $_SESSION['name'] = $name;
  $_SESSION['email'] = $email; // zum Vorausfüllen des Bestellformulars
  $_SESSION['last_activity'] = time(); // Start für die Leerlauf-Abmeldung
  $_SESSION['password_stamp'] = password_stamp($pdo, $userId, $email); // neues Passwort beendet die Sitzung
  ensure_cart_and_log_login($pdo, $userId);
  privacy_cleanup($pdo);
}

// Jeder User hat genau einen Warenkorb (falls er noch fehlt, jetzt anlegen); Login protokollieren.
// Beides in einem Schritt, weil sp_login_protokollieren beides macht.
function ensure_cart_and_log_login(PDO $pdo, int $userId): void {
  $ip = $_SERVER['REMOTE_ADDR'] ?? null;
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_login_protokollieren(?, ?)', [$userId, $ip]);
    return;
  }
  $pdo->prepare('INSERT IGNORE INTO carts (user_id) VALUES (?)')->execute([$userId]);
  $pdo->prepare('INSERT INTO login_log (user_id, ip_address) VALUES (?, ?)')->execute([$userId, $ip]);
}

// USER zur E-Mail suchen (Login, Admin-Login, Registrierung). false = nicht gefunden.
// Zu lange Eingaben gibt es als Konto nicht (die Prozedur würde sie mit einem Serverfehler ablehnen).
function find_user(PDO $pdo, string $email): array|false {
  if (strlen($email) > EMAIL_MAX_LENGTH) return false;
  if (USE_PROCEDURES) {
    return (db_call($pdo, 'sp_benutzer_suchen(?)', [$email])[0] ?? [])[0] ?? false;
  }
  $stmt = $pdo->prepare('SELECT user_id, name, password_hash FROM users WHERE email = ?');
  $stmt->execute([$email]);
  return $stmt->fetch();
}

// PASSWORT PRÜFEN (Shop-Login, Admin-Login). Auch ohne User wird ein Hash geprüft,
// damit die Antwortzeit nicht verrät, ob es die E-Mail-Adresse gibt.
const DUMMY_PASSWORD_HASH = '$2y$10$sF.RRinyNcEd.JIu7Q9UjuQjQC6WoWjg1zK82ZKtfGpc7kzGo6QwS';
function password_matches(array|false $user, string $password): bool {
  return password_verify($password, $user['password_hash'] ?? DUMMY_PASSWORD_HASH) && $user;
}

// ADMIN: Rolle bei jeder Anfrage frisch aus der Datenbank lesen (Änderungen gelten sofort).
// Fehlt die Spalte role noch (update_admin.sql nicht importiert), ist niemand Admin.
function user_is_admin(PDO $pdo, int $userId): bool {
  try {
    if (USE_PROCEDURES) {
      $rows = db_call($pdo, 'sp_benutzer_rolle(?)', [$userId])[0] ?? [];
      return ($rows[0]['role'] ?? '') === 'admin';
    }
    $stmt = $pdo->prepare('SELECT role FROM users WHERE user_id = ?');
    $stmt->execute([$userId]);
    return $stmt->fetchColumn() === 'admin';
  } catch (PDOException $e) {
    return false;
  }
}

// Zugang nur nach dem Admin-Login auf admin.html (api/admin/admin_login.php setzt admin_ok)
// und nur, solange das Konto in der Datenbank noch die Rolle admin hat.
function require_admin(PDO $pdo): int {
  if (empty($_SESSION['user_id']) || empty($_SESSION['admin_ok'])) {
    json_response(['error' => 'Admin-Login erforderlich.'], 401);
  }
  $userId = (int) $_SESSION['user_id'];
  if (!user_is_admin($pdo, $userId)) {
    unset($_SESSION['admin_ok']);
    json_response(['error' => 'Nur für Administratoren.'], 401);
  }
  return $userId;
}

// CSRF-SCHUTZ für die Admin-Funktionen: geheimes Token pro Session,
// muss bei jeder Änderung im Header X-CSRF-Token mitgeschickt werden.
function csrf_token(): string {
  if (empty($_SESSION['csrf'])) {
    $_SESSION['csrf'] = bin2hex(random_bytes(32));
  }
  return $_SESSION['csrf'];
}

function check_csrf(): void {
  $sent = $_SERVER['HTTP_X_CSRF_TOKEN'] ?? '';
  if (empty($_SESSION['csrf']) || !is_string($sent) || !hash_equals($_SESSION['csrf'], $sent)) {
    json_response(['error' => 'Sicherheits-Token ungültig. Bitte Seite neu laden.'], 403);
  }
}
