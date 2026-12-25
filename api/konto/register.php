<?php
// REGISTRIERUNG: User und Warenkorb anlegen, danach direkt einloggen.
require __DIR__ . '/../../includes/config.php';

$data = read_json_post();
$name = trim((string) ($data['name'] ?? ''));
$email = strtolower(trim((string) ($data['email'] ?? '')));
$password = (string) ($data['password'] ?? '');

// EINGABEN PRÜFEN
require_valid_name_and_email($name, $email);
if (!is_valid_password($password)) {
  json_response(['error' => 'Das Passwort muss 8 bis 72 Zeichen lang sein.'], 422);
}

// E-MAIL AUF DUPLIKAT PRÜFEN. Die Meldung verrät, dass es das Konto gibt (nötig, damit Kunden
// wissen, dass sie sich anmelden können). Darum zählt sie wie ein Fehlversuch für die IP-Sperre:
// So kann niemand in grosser Zahl ausprobieren, welche E-Mail-Adressen Kunden sind.
login_bremse_pruefen(null);
if (find_user($pdo, $email)) {
  login_fehler_merken(null);
  json_response(['error' => 'Diese E-Mail-Adresse ist bereits registriert.'], 409);
}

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
