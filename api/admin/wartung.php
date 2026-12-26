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
// (z. B. tf_vorschau=1) hilft darum nicht. Beim Ausschalten werden alle Schlüssel gelöscht,
// beim Abmelden (Knopf oder Leerlauf) der Schlüssel dieses Browsers.
// Die Vorschau-Funktionen (vorschau_erlauben/beenden/entziehen) stehen in includes/wartung_vorschau.php.
require __DIR__ . '/../../includes/config.php';

const WARTUNG_DATEI = __DIR__ . '/../../wartung.an';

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
