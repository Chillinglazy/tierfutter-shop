<?php
// Tierfutter-Shop – Anmelde-Bremse: Schutz vor Passwort-Raten (Shop-Login, Admin-Login, Registrierung).
// Wird von includes/config.php eingebunden (nur Konstanten und Funktionen, kein Ablauf).
// Braucht aus config.php json_response() und DB_NAME/DB_PASS (Schlüssel für die Dateinamen).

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

const LOGIN_GESPERRT = 'Zu viele falsche Anmeldeversuche. Bitte in %d Minuten erneut versuchen.';

// Gesperrt? Dann 429 mit Wartezeit senden. $email = null prüft nur die IP-Adresse (Registrierung).
function login_bremse_pruefen(?string $email): void {
  foreach (login_bremse_dateien($email) as [$datei, $max]) {
    bremse_sperre_melden(login_fehler_lesen($datei), $max, LOGIN_GESPERRT);
  }
}

// Grenze erreicht ($max Zeitpunkte im Zeitfenster)? Dann 429 mit der Wartezeit in $meldung (%d = Minuten).
function bremse_sperre_melden(array $zeiten, int $max, string $meldung): void {
  if (count($zeiten) < $max) return;
  sort($zeiten);
  $frei = $zeiten[count($zeiten) - $max] + LOGIN_SPERRE_SEKUNDEN; // dann ist wieder ein Versuch frei
  json_response(['error' => sprintf($meldung, max(1, (int) ceil(($frei - time()) / 60)))], 429);
}

// Fehlversuch zählen. $email = null zählt nur für die IP-Adresse (Registrierung mit vergebener E-Mail).
function login_fehler_merken(?string $email): void {
  foreach (login_bremse_dateien($email) as [$datei]) {
    bremse_zeitpunkt_merken($datei, login_fehler_lesen($datei));
  }
  if (random_int(1, LOGIN_AUFRAEUMEN_JEDES) === 1) login_bremse_aufraeumen();
}

function bremse_zeitpunkt_merken(string $datei, array $zeiten): void {
  $zeiten[] = time();
  if (@file_put_contents($datei, implode(',', $zeiten), LOCK_EX) === false) {
    error_log('Anmelde-Bremse: Datei nicht schreibbar: ' . $datei);
  }
}

// EIGENE GRENZE für eine Aktion (z. B. „Passwort vergessen“ pro IP): höchstens $max Mal im Zeitfenster
// LOGIN_SPERRE_SEKUNDEN, sonst 429 mit $meldung. Zählt jeden erlaubten Aufruf. Gleiche Dateien und
// gleiches Aufräumen wie die Anmelde-Bremse; fällt das Schreiben aus, wird nur nicht gebremst.
function bremse_zaehlen(string $art, string $wert, int $max, string $meldung): void {
  $datei = login_bremse_datei($art, $wert);
  $zeiten = login_fehler_lesen($datei);
  bremse_sperre_melden($zeiten, $max, $meldung);
  bremse_zeitpunkt_merken($datei, $zeiten);
}

// DATENSPARSAMKEIT: abgelaufene Zähler-Dateien löschen (bei etwa jedem LOGIN_AUFRAEUMEN_JEDES-ten Fehlversuch
// und bei privacy_cleanup(), damit sie auch ohne weitere Fehlversuche verschwinden).
// TEMPO: Das Durchsehen kostet pro Datei eine Abfrage beim Dateisystem (bei einem Angriff mit vielen IP-Adressen
// Tausende Dateien, gemessen 20 000 Dateien ≈ 5 s). Darum höchstens einmal pro LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN für
// alle Besucher zusammen; die Marken-Datei merkt sich den letzten Durchgang. Abgelaufene Zeitpunkte zählen ohnehin
// nicht mehr (login_fehler_lesen), die Datei verschwindet so spätestens eine Minute später.
const LOGIN_AUFRAEUMEN_JEDES = 20;
const LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN = 60;
const LOGIN_AUFRAEUMEN_MARKE = 'zuletzt-aufgeraeumt'; // kein HMAC-Name, fällt nie mit einem Zähler zusammen
function login_bremse_aufraeumen(): void {
  if (!login_bremse_aufraeumen_faellig()) return;
  foreach (glob(login_bremse_ordner() . '/*') ?: [] as $datei) {
    if (@filemtime($datei) < time() - LOGIN_SPERRE_SEKUNDEN) @unlink($datei);
  }
}

// Letzter Durchgang länger als LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN her? Dann jetzt (Marke neu setzen).
function login_bremse_aufraeumen_faellig(): bool {
  $marke = login_bremse_ordner() . '/' . LOGIN_AUFRAEUMEN_MARKE;
  if (is_file($marke) && @filemtime($marke) > time() - LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN) return false;
  @touch($marke);
  return true;
}

// Richtiges Passwort: Fehlversuche dieser E-Mail-Adresse vergessen (die IP-Zählung bleibt).
function login_fehler_vergessen(string $email): void {
  $datei = login_bremse_datei('email', $email);
  if (is_file($datei)) @unlink($datei);
}
