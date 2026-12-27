<?php
// LOGOUT: Session-Daten, Session-Cookie und Session löschen, dazu die Wartungs-Vorschau dieses Browsers.
require __DIR__ . '/../../includes/config.php';

read_json_post();

$_SESSION = [];
$params = session_get_cookie_params();
setcookie(session_name(), '', [
  'expires' => time() - 3600,
  'path' => $params['path'],
  'secure' => $params['secure'],
  'httponly' => true,
  'samesite' => 'Strict',
]);
session_destroy();
vorschau_entziehen();

// wartung: Der Browser zeigt dann die Wartungsseite (dort steht der Weg zurück in den Admin-Bereich)
json_response(['ok' => true, 'wartung' => wartung_aktiv()]);
