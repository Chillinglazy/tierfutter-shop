<?php
// SESSION: Wer ist eingeloggt? Wird beim Laden der Seite abgefragt.
require __DIR__ . '/../../includes/config.php';

privacy_cleanup_once_per_visit($pdo); // Datenschutz-Fristen auch, wenn sich lange niemand anmeldet

if (empty($_SESSION['user_id'])) {
  json_response(['user' => null]);
}
json_response(['user' => [
  'name' => $_SESSION['name'],
  'email' => $_SESSION['email'] ?? '',
  'admin' => user_is_admin($pdo, (int) $_SESSION['user_id']),
]]);
