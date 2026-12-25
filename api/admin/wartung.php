<?php
// WARTUNGSMODUS (nur Admins): Kunden sehen statt des Shops die Seite wartung.html.
// GET                                   → {aktiv: true|false, seit: "2026-12-25T13:00:00+00:00"|null, csrf}
// POST {action:"an"|"aus"} mit Header X-CSRF-Token → wie GET
// Schalter ist die Datei wartung.an im Website-Ordner (die .htaccess prüft nur, ob sie da ist).
// So geht es auch ohne PHP: in FileZilla wartung.aus ↔ wartung.an umbenennen.
//
// VORSCHAU für Admins: Solange die Wartung an ist, bekommt der Browser des Admins das Cookie
// tf_vorschau=<zufälliger Schlüssel> (HttpOnly). Die .htaccess lässt nur durch, wer einen Schlüssel hat,
// zu dem es die Datei includes/wartung-vorschau/<Schlüssel> gibt. Ein selbst gesetztes Cookie
// (z. B. tf_vorschau=1) hilft darum nicht. Beim Ausschalten werden alle Schlüssel gelöscht.
require __DIR__ . '/../../includes/config.php';

const WARTUNG_DATEI = __DIR__ . '/../../wartung.an';
const VORSCHAU_COOKIE = 'tf_vorschau';                                  // Name auch in .htaccess
const VORSCHAU_ORDNER = __DIR__ . '/../../includes/wartung-vorschau';  // gesperrt per includes/.htaccess
const VORSCHAU_SEKUNDEN = 86400;                                        // Schlüssel gilt höchstens einen Tag

function vorschau_cookie(string $wert, int $ablauf): void {
  setcookie(VORSCHAU_COOKIE, $wert, [
    'expires' => $ablauf, 'path' => '/', 'httponly' => true, 'secure' => is_https(), 'samesite' => 'Lax',
  ]);
}

// Gültiger Schlüssel dieses Browsers (Datei vorhanden und nicht abgelaufen) oder null
function vorschau_schluessel(): ?string {
  $wert = $_COOKIE[VORSCHAU_COOKIE] ?? '';
  if (!is_string($wert) || !preg_match('/^[a-f0-9]{64}$/', $wert)) return null;
  $datei = VORSCHAU_ORDNER . '/' . $wert;
  return is_file($datei) && filemtime($datei) > time() - VORSCHAU_SEKUNDEN ? $wert : null;
}

// Abgelaufene (bzw. mit $alle = true alle) Schlüssel löschen
function vorschau_aufraeumen(bool $alle): void {
  foreach (glob(VORSCHAU_ORDNER . '/*') ?: [] as $datei) {
    if ($alle || filemtime($datei) <= time() - VORSCHAU_SEKUNDEN) @unlink($datei);
  }
}

// Wartung an: diesem Admin-Browser einen Schlüssel geben (falls er noch keinen gültigen hat)
function vorschau_erlauben(): void {
  vorschau_aufraeumen(false);
  if (vorschau_schluessel() !== null) return;
  $wert = bin2hex(random_bytes(32));
  if (!is_dir(VORSCHAU_ORDNER)) @mkdir(VORSCHAU_ORDNER, 0700, true);
  if (@file_put_contents(VORSCHAU_ORDNER . '/' . $wert, '') === false) {
    error_log('Wartungs-Vorschau: Schlüssel nicht speicherbar in ' . VORSCHAU_ORDNER);
    return; // Wartung geht trotzdem, nur ohne Vorschau
  }
  vorschau_cookie($wert, time() + VORSCHAU_SEKUNDEN);
}

// Wartung aus: alle Schlüssel und das Cookie löschen
function vorschau_beenden(): void {
  vorschau_aufraeumen(true);
  if (isset($_COOKIE[VORSCHAU_COOKIE])) vorschau_cookie('', time() - 3600);
}

function wartung_status(): array {
  $aktiv = is_file(WARTUNG_DATEI);
  $aktiv ? vorschau_erlauben() : vorschau_beenden();
  return [
    'aktiv' => $aktiv,
    // mit Zeitzone, damit der Browser die Ortszeit anzeigt
    'seit' => $aktiv ? date(DATE_ATOM, (int) filemtime(WARTUNG_DATEI)) : null,
    'csrf' => csrf_token(),
  ];
}

require_admin($pdo);

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  json_response(wartung_status());
}

check_csrf();
$data = read_json_post();
$action = $data['action'] ?? '';

if ($action === 'an') {
  if (!is_file(WARTUNG_DATEI) && file_put_contents(WARTUNG_DATEI, "Wartungsmodus eingeschaltet im Admin-Bereich\n") === false) {
    json_response(['error' => 'Konnte den Wartungsmodus nicht einschalten (keine Schreibrechte). In FileZilla wartung.aus in wartung.an umbenennen.'], 500);
  }
  clearstatcache();
  json_response(wartung_status());
}

if ($action === 'aus') {
  if (is_file(WARTUNG_DATEI) && !unlink(WARTUNG_DATEI)) {
    json_response(['error' => 'Konnte den Wartungsmodus nicht ausschalten. In FileZilla wartung.an in wartung.aus umbenennen.'], 500);
  }
  clearstatcache();
  json_response(wartung_status());
}

json_response(['error' => 'Unbekannte Aktion.'], 400);
