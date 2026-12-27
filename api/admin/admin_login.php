<?php
// ADMIN-LOGIN: Zugang zur Datenbankverwaltung (admin.html).
// Ein normaler Shop-Login reicht nicht: Wer die Datenbankverwaltung öffnet, muss sich
// dort mit E-Mail und Passwort eines Admin-Kontos anmelden. Erst dann setzt der Server
// $_SESSION['admin_ok'], das require_admin() bei jeder Admin-Anfrage prüft.
// POST {email, password}  → anmelden
// POST {action: 'logout'} → nur den Admin-Zugang beenden (Shop-Login bleibt)
require __DIR__ . '/../../includes/config.php';

$data = read_json_post();

if (($data['action'] ?? '') === 'logout') {
  unset($_SESSION['admin_ok']);
  vorschau_entziehen(); // Wartungs-Vorschau gehört zum Admin-Zugang
  json_response(['ok' => true]);
}

$email = strtolower(trim((string) ($data['email'] ?? '')));
$password = (string) ($data['password'] ?? '');

$user = find_user($pdo, $email);
$konto = login_konto($user, $email);
login_versuch_zaehlen($konto); // gleiche Sperre wie beim Shop-Login
if (!password_matches($user, $password)) {
  json_response(['error' => 'E-Mail oder Passwort ist falsch.'], 401);
}
login_erfolgreich($konto); // Passwort stimmt (auch wenn das Konto kein Admin ist): kein Fehlversuch
if (!user_is_admin($pdo, (int) $user['user_id'])) {
  json_response(['error' => 'Dieses Konto hat keine Admin-Rechte.'], 403);
}

log_in($pdo, (int) $user['user_id'], $user['name'], $email);
$_SESSION['admin_ok'] = true;
json_response(['user' => ['name' => $user['name'], 'email' => $email, 'admin' => true]]);
