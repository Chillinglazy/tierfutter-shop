<?php
// LOGIN: E-Mail und Passwort prüfen, Session starten.
require __DIR__ . '/../../includes/config.php';

$data = read_json_post();
$email = strtolower(trim((string) ($data['email'] ?? '')));
$password = (string) ($data['password'] ?? '');

$user = find_user($pdo, $email);
$konto = login_konto($user, $email);
login_versuch_zaehlen($konto); // zu viele Fehlversuche → 429, Passwort gar nicht erst prüfen
if (!password_matches($user, $password)) {
  // Gleiche Meldung für falsche E-Mail und falsches Passwort (der Versuch ist schon gezählt).
  json_response(['error' => 'E-Mail oder Passwort ist falsch.'], 401);
}

// Hash bei Bedarf auf neuen Standard aktualisieren.
if (password_needs_rehash($user['password_hash'], PASSWORD_DEFAULT)) {
  $newHash = password_hash($password, PASSWORD_DEFAULT);
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_passwort_aendern(?, ?)', [$user['user_id'], $newHash]);
  } else {
    $pdo->prepare('UPDATE users SET password_hash = ? WHERE user_id = ?')->execute([$newHash, $user['user_id']]);
  }
}

login_erfolgreich($konto);
log_in($pdo, (int) $user['user_id'], $user['name'], $email);
json_response(['user' => [
  'name' => $user['name'],
  'email' => $email,
  'admin' => user_is_admin($pdo, (int) $user['user_id']),
]]);
