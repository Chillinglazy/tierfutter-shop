<?php
// Tierfutter-Shop – Wartungsmodus: Schalter-Datei und Vorschau für Admins (Cookie tf_vorschau + Schlüsseldatei).
// Wird von includes/config.php eingebunden (nur Konstanten und Funktionen, kein Ablauf).
// Aufrufer: api/admin/wartung.php (an/aus), Abmelden in api/konto/logout.php (fragt auch wartung_aktiv())
// und api/admin/admin_login.php, start_session() in config.php (Vorschau nur mit Admin-Sitzung, deckt auch die Leerlauf-Abmeldung ab).

const WARTUNG_DATEI = __DIR__ . '/../wartung.an';      // Schalter: Datei da = Wartung an; Name auch in .htaccess
const VORSCHAU_COOKIE = 'tf_vorschau';                 // Name auch in .htaccess
const VORSCHAU_ORDNER = __DIR__ . '/wartung-vorschau'; // gesperrt per includes/.htaccess, Pfad auch in .htaccess
const VORSCHAU_SEKUNDEN = 86400;                       // Schlüssel gilt höchstens einen Tag
const VORSCHAU_BIS_BROWSER_ZU = 0;                     // Cookie ohne Ablaufdatum: endet mit dem Browser

function wartung_aktiv(): bool {
  return is_file(WARTUNG_DATEI);
}

function vorschau_cookie(string $wert, int $ablauf): void {
  setcookie(VORSCHAU_COOKIE, $wert, [
    'expires' => $ablauf, 'path' => '/', 'httponly' => true, 'secure' => is_https(), 'samesite' => 'Lax',
  ]);
}

// Cookie im Browser löschen (nur wenn er eins geschickt hat)
function vorschau_cookie_loeschen(): void {
  if (isset($_COOKIE[VORSCHAU_COOKIE])) vorschau_cookie('', time() - 3600);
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
    if ($alle || @filemtime($datei) <= time() - VORSCHAU_SEKUNDEN) @unlink($datei);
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
  vorschau_cookie($wert, VORSCHAU_BIS_BROWSER_ZU);
}

// Wartung aus: alle Schlüssel und das Cookie löschen
function vorschau_beenden(): void {
  vorschau_aufraeumen(true);
  vorschau_cookie_loeschen();
}

// Abmelden (Shop, Admin-Bereich oder Leerlauf): Schlüssel DIESES Browsers ungültig machen und das Cookie löschen,
// damit am geteilten Gerät die nächste Person den Shop während der Wartung nicht sieht.
// Der Cookie-Wert wird nur als 64 Hex-Zeichen angenommen (vorschau_schluessel), Pfad-Tricks löschen nichts.
function vorschau_entziehen(): void {
  $wert = vorschau_schluessel();
  if ($wert !== null) @unlink(VORSCHAU_ORDNER . '/' . $wert);
  vorschau_cookie_loeschen();
}

// Die Vorschau gehört zur Admin-Sitzung: Ist diese weg (abgemeldet, Leerlauf, Browser geschlossen,
// Session vom Server weggeräumt), wird ein noch vorhandener Schlüssel bei der nächsten PHP-Anfrage
// entzogen (spätestens beim Laden der Seite über api/konto/session.php). Aufruf: start_session().
function vorschau_an_sitzung_binden(): void {
  if (empty($_SESSION['admin_ok']) && isset($_COOKIE[VORSCHAU_COOKIE])) vorschau_entziehen();
}
