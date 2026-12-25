<?php
// Tierfutter-Shop – Datenbankverbindung, Session und Hilfsfunktionen.
// Wird von allen PHP-Endpunkten in api/ mit require eingebunden.

const MAX_QUANTITY = 99; // gleich wie CHECK in schema.sql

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

// START der Anfrage, Reihenfolge oben: JSON-Kopfzeilen → config.local.php → Datenbank → Session.
// Alles darunter sind nur Konstanten und Funktionen.
start_session();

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

// HTTPS erkannt? alwaysdata meldet es über HTTPS bzw. den Proxy-Header X-Forwarded-Proto.
function is_https(): bool {
  return (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
    || strtolower($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
}

// SESSION starten: Cookie nur für diese Seite, nicht per JavaScript lesbar, bei HTTPS nur verschlüsselt.
// strict_mode: Eine vom Browser erfundene Session-ID wird nicht übernommen (Schutz vor Session-Fixation).
// gc_maxlifetime: Der Server darf die Session nicht vor der Leerlauf-Grenze wegräumen.
function start_session(): void {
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
    return;
  }
  $_SESSION['last_activity'] = time();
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

// NAME UND E-MAIL PRÜFEN (Registrierung, Support-Anfrage): Höchstlängen wie in schema.sql.
const NAME_MAX_LENGTH = 100;   // users.name, support_tickets.name
const EMAIL_MAX_LENGTH = 255;  // users.email, orders.email, support_tickets.email
const EMAIL_INVALID = 'Bitte eine gültige E-Mail-Adresse eingeben.';
// PASSWORT (Registrierung, SQL-Editor): password_hash (bcrypt) berücksichtigt nur die ersten 72 Bytes.
const PASSWORD_MIN_LENGTH = 8;
const PASSWORD_MAX_LENGTH = 72;

function is_valid_password(string $password): bool {
  return strlen($password) >= PASSWORD_MIN_LENGTH && strlen($password) <= PASSWORD_MAX_LENGTH;
}

function is_valid_email(string $email): bool {
  return filter_var($email, FILTER_VALIDATE_EMAIL) !== false && strlen($email) <= EMAIL_MAX_LENGTH;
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
// und dabei alte IP-Adressen entfernen (privacy_cleanup, Datenschutz-Fristen unten).
function log_in(PDO $pdo, int $userId, string $name, string $email): void {
  session_regenerate_id(true);
  unset($_SESSION['csrf']); // neues Token für die neue Session
  $_SESSION['user_id'] = $userId;
  $_SESSION['name'] = $name;
  $_SESSION['email'] = $email; // zum Vorausfüllen des Bestellformulars
  $_SESSION['last_activity'] = time(); // Start für die Leerlauf-Abmeldung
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

// DATENSCHUTZ-FRISTEN (stehen auch in datenschutz.html): IP-Adressen nur so lange wie nötig.
const LOGIN_LOG_AUFBEWAHRUNG_MONATE = 6; // Login-Protokoll (Zeitpunkt + IP) danach löschen
const SUPPORT_IP_AUFBEWAHRUNG_TAGE = 1;  // IP einer Support-Anfrage danach leeren (Spam-Grenze braucht nur 1 Stunde)

// Alte Login-Einträge löschen, alte Support-IPs leeren, abgelaufene Zähler der Anmelde-Bremse löschen. Aufrufer:
// log_in(), neue Support-Anfrage (api/support/tickets.php), Admin-Liste der Support-Anfragen (api/admin/support.php)
// und einmal pro Besuch privacy_cleanup_once_per_visit() (api/konto/session.php).
// Fehler (z. B. Prozedur online noch nicht eingespielt) landen nur im Log: Login und Support laufen weiter.
function privacy_cleanup(PDO $pdo): void {
  cleanup_step('Login-Protokoll', fn() => delete_old_logins($pdo));
  cleanup_step('Support-IP', fn() => clear_old_support_ips($pdo));
  login_bremse_aufraeumen(login_bremse_ordner());
}

// Damit die Fristen auch greifen, wenn wochenlang niemand sich anmeldet (nur Gäste):
// einmal pro Browser-Sitzung beim Laden der Seite (api/konto/session.php) aufräumen.
function privacy_cleanup_once_per_visit(PDO $pdo): void {
  if (!empty($_SESSION['privacy_cleanup_done'])) return;
  $_SESSION['privacy_cleanup_done'] = true;
  privacy_cleanup($pdo);
}

function delete_old_logins(PDO $pdo): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_login_log_aufraeumen(?)', [LOGIN_LOG_AUFBEWAHRUNG_MONATE]);
    return;
  }
  $pdo->prepare('DELETE FROM login_log WHERE login_at < NOW() - INTERVAL ? MONTH')
    ->execute([LOGIN_LOG_AUFBEWAHRUNG_MONATE]);
}

function clear_old_support_ips(PDO $pdo): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_ip_leeren(?)', [SUPPORT_IP_AUFBEWAHRUNG_TAGE]);
    return;
  }
  $pdo->prepare('UPDATE support_tickets SET ip_address = NULL
    WHERE ip_address IS NOT NULL AND created_at < NOW() - INTERVAL ? DAY')
    ->execute([SUPPORT_IP_AUFBEWAHRUNG_TAGE]);
}

// Ein Aufräum-Schritt: DB-Fehler nur ins Log schreiben, damit Login und Support weiterlaufen.
function cleanup_step(string $label, callable $step): void {
  try {
    $step();
  } catch (PDOException $e) {
    error_log("Datenschutz-Aufräumen ($label) fehlgeschlagen: " . $e->getMessage());
  }
}

// USER zur E-Mail suchen (Login, Admin-Login, Registrierung). false = nicht gefunden.
function find_user(PDO $pdo, string $email): array|false {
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

// ANMELDE-BREMSE (Schutz vor Passwort-Raten): Nach zu vielen falschen Passwörtern ist die Anmeldung
// für eine Weile gesperrt – pro E-Mail-Adresse (Raten eines Kontos) und pro IP-Adresse (viele Konten).
// Gilt für Shop-Login und Admin-Login; die Registrierung prüft nur die IP-Sperre (E-Mail-Suche).
// Gespeichert werden nur Zeitpunkte, in Dateien im Temp-Ordner des Servers; der Dateiname ist ein
// HMAC aus IP bzw. E-Mail (nicht zurückrechenbar). Nach LOGIN_SPERRE_SEKUNDEN zählen die Versuche nicht mehr.
// AUSFALL: Kann der Server nicht schreiben, wird nur nicht gebremst (Fehler im Log), die Anmeldung geht.
const LOGIN_MAX_FEHLER_EMAIL = 10; // falsche Passwörter pro E-Mail-Adresse im Zeitfenster
const LOGIN_MAX_FEHLER_IP = 100;   // falsche Passwörter pro IP-Adresse (hoch: in einer Schule teilen sich viele Geräte eine IP)
const LOGIN_SPERRE_SEKUNDEN = 900; // Zeitfenster und Sperrdauer: 15 Minuten

// Ordner für die Zähler (eigener Name pro Website-Ordner, nur für den Besitzer lesbar).
// Temp-Ordner des Servers, sonst der Ordner der Sessions. Einmal pro Anfrage gesucht (static).
function login_bremse_ordner(): string {
  static $gefunden = null;
  return $gefunden ??= login_bremse_ordner_suchen();
}

function login_bremse_ordner_suchen(): string {
  $name = '/tierfutter-anmeldung-' . substr(hash('sha256', __DIR__), 0, 12);
  foreach ([sys_get_temp_dir(), session_save_path()] as $basis) {
    $ordner = rtrim((string) $basis, '/\\') . $name;
    if ($basis !== '' && (is_dir($ordner) || @mkdir($ordner, 0700, true))) return $ordner;
  }
  error_log('Anmelde-Bremse: kein beschreibbarer Ordner gefunden');
  return sys_get_temp_dir() . $name;
}

function login_bremse_datei(string $art, string $wert): string {
  return login_bremse_ordner() . '/' . hash_hmac('sha256', $art . '|' . $wert, DB_NAME . '|' . DB_PASS);
}

// Zeitpunkte der Fehlversuche im Zeitfenster (ältere fallen weg)
function login_fehler_lesen(string $datei): array {
  $text = is_file($datei) ? @file_get_contents($datei) : '';
  $grenze = time() - LOGIN_SPERRE_SEKUNDEN;
  return array_values(array_filter(array_map('intval', explode(',', (string) $text)), fn($t) => $t > $grenze));
}

// Zähler-Dateien mit ihrer Grenze: IP-Adresse und (wenn angegeben) E-Mail-Adresse
function login_bremse_dateien(?string $email): array {
  $dateien = [[login_bremse_datei('ip', $_SERVER['REMOTE_ADDR'] ?? ''), LOGIN_MAX_FEHLER_IP]];
  if ($email !== null) $dateien[] = [login_bremse_datei('email', $email), LOGIN_MAX_FEHLER_EMAIL];
  return $dateien;
}

// Gesperrt? Dann 429 mit Wartezeit senden. $email = null prüft nur die IP-Adresse (Registrierung).
function login_bremse_pruefen(?string $email): void {
  foreach (login_bremse_dateien($email) as [$datei, $max]) {
    $fehler = login_fehler_lesen($datei);
    if (count($fehler) >= $max) {
      sort($fehler);
      $frei = $fehler[count($fehler) - $max] + LOGIN_SPERRE_SEKUNDEN; // dann ist wieder ein Versuch frei
      $minuten = max(1, (int) ceil(($frei - time()) / 60));
      json_response(['error' => "Zu viele falsche Anmeldeversuche. Bitte in $minuten Minuten erneut versuchen."], 429);
    }
  }
}

// Fehlversuch zählen. $email = null zählt nur für die IP-Adresse (Registrierung mit vergebener E-Mail).
function login_fehler_merken(?string $email): void {
  foreach (login_bremse_dateien($email) as [$datei]) {
    $fehler = login_fehler_lesen($datei);
    $fehler[] = time();
    if (@file_put_contents($datei, implode(',', $fehler), LOCK_EX) === false) {
      error_log('Anmelde-Bremse: Datei nicht schreibbar: ' . $datei);
    }
  }
  if (random_int(1, LOGIN_AUFRAEUMEN_JEDES) === 1) login_bremse_aufraeumen(login_bremse_ordner());
}

// DATENSPARSAMKEIT: abgelaufene Zähler-Dateien löschen (bei etwa jedem LOGIN_AUFRAEUMEN_JEDES-ten Fehlversuch
// und bei privacy_cleanup(), damit sie auch ohne weitere Fehlversuche verschwinden).
const LOGIN_AUFRAEUMEN_JEDES = 20;
function login_bremse_aufraeumen(string $ordner): void {
  foreach (glob($ordner . '/*') ?: [] as $datei) {
    if (@filemtime($datei) < time() - LOGIN_SPERRE_SEKUNDEN) @unlink($datei);
  }
}

// Richtiges Passwort: Fehlversuche dieser E-Mail-Adresse vergessen (die IP-Zählung bleibt).
function login_fehler_vergessen(string $email): void {
  $datei = login_bremse_datei('email', $email);
  if (is_file($datei)) @unlink($datei);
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
