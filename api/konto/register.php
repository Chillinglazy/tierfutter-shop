<?php
// REGISTRIERUNG: User und Warenkorb anlegen, danach direkt einloggen.
require __DIR__ . '/../../includes/config.php';

// Neue Konten pro IP-Adresse im Zeitfenster der Anmelde-Bremse (LOGIN_SPERRE_SEKUNDEN = 15 Minuten).
// Gegen Spam mit Wegwerf-Konten: Jedes neue Konto hätte beim Support wieder eigene Anfragen frei
// (SUPPORT_MAX_PER_HOUR; alle Konten zusammen begrenzt SUPPORT_MAX_PRO_ANSCHLUSS).
// Eine Schulklasse an einer IP (rund 30 Personen) kommt nicht an die Grenze.
const REGISTRIERUNG_MAX_PRO_IP = 50;
const REGISTRIERUNG_GESPERRT = 'Von diesem Internet-Anschluss wurden gerade sehr viele Konten angelegt. '
  . 'Bitte in %d Minuten erneut versuchen.';

$data = read_json_post();
$name = trim((string) ($data['name'] ?? ''));
$email = strtolower(trim((string) ($data['email'] ?? '')));
$password = (string) ($data['password'] ?? '');

// EINGABEN PRÜFEN
require_valid_name_and_email($name, $email);
if (!is_valid_password($password)) {
  json_response(['error' => PASSWORD_INVALID], 422);
}

// E-MAIL AUF DUPLIKAT PRÜFEN. Die Meldung verrät, dass es das Konto gibt (nötig, damit Kunden
// wissen, dass sie sich anmelden können). Darum zählt sie wie ein Fehlversuch für die IP-Sperre:
// So kann niemand in grosser Zahl ausprobieren, welche E-Mail-Adressen Kunden sind.
login_bremse_pruefen(null);
if (find_user($pdo, $email)) {
  login_fehler_merken(null);
  json_response(['error' => 'Diese E-Mail-Adresse ist bereits registriert.'], 409);
}

// GRENZE PRO IP: zählt jedes neue Konto (vor dem Anlegen, damit gleichzeitige Anfragen nicht vorbeikommen)
bremse_zaehlen('registrierung-ip', ip_anschluss(), REGISTRIERUNG_MAX_PRO_IP, REGISTRIERUNG_GESPERRT);

// USER UND WARENKORB ZUSAMMEN ANLEGEN (alles oder nichts)
try {
  $hash = password_hash($password, PASSWORD_DEFAULT);
  if (USE_PROCEDURES) {
    // Die Prozedur hat ihre eigene Transaktion
    db_call($pdo, 'sp_benutzer_registrieren(?, ?, ?, @user_id)', [$name, $email, $hash]);
    $userId = (int) db_var($pdo, '@user_id');
  } else {
    $pdo->beginTransaction();
    $pdo->prepare('INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)')
      ->execute([$name, $email, $hash]);
    $userId = (int) $pdo->lastInsertId();
    $pdo->prepare('INSERT INTO carts (user_id) VALUES (?)')->execute([$userId]);
    $pdo->commit();
  }
} catch (PDOException $e) {
  if ($pdo->inTransaction()) $pdo->rollBack();
  // 23000: UNIQUE verletzt, falls zwei Registrierungen gleichzeitig kamen.
  if ($e->getCode() === '23000') {
    json_response(['error' => 'Diese E-Mail-Adresse ist bereits registriert.'], 409);
  }
  throw $e;
}

log_in($pdo, $userId, $name, $email);
json_response(['user' => ['name' => $name, 'email' => $email]], 201);
