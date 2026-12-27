<?php
// Tierfutter-Shop – Anmelde-Bremse: Schutz vor Passwort-Raten (Shop-Login, Admin-Login, Registrierung).
// Wird von includes/config.php eingebunden (nur Konstanten und Funktionen, kein Ablauf).
// Braucht aus config.php json_response() und DB_NAME/DB_PASS (Schlüssel für die Dateinamen).

// ANMELDE-BREMSE (Schutz vor Passwort-Raten): Nach zu vielen falschen Passwörtern ist die Anmeldung
// für eine Weile gesperrt – pro Konto (Raten eines Kontos) und pro IP-Adresse (viele Konten).
// Gilt für Shop-Login und Admin-Login; die Registrierung prüft nur die IP-Sperre (E-Mail-Suche).
// Gespeichert werden nur Zeitpunkte, in Dateien im Temp-Ordner des Servers; der Dateiname ist ein
// HMAC aus IP bzw. Konto (nicht zurückrechenbar). Nach LOGIN_SPERRE_SEKUNDEN zählen die Versuche nicht mehr.
// AUSFALL: Kann der Server nicht schreiben, wird nur nicht gebremst (Fehler im Log), die Anmeldung geht.
const LOGIN_MAX_FEHLER_EMAIL = 10; // falsche Passwörter pro Konto im Zeitfenster
const LOGIN_MAX_FEHLER_IP = 100;   // falsche Passwörter pro IP-Adresse (hoch: in einer Schule teilen sich viele Geräte eine IP)
const LOGIN_SPERRE_SEKUNDEN = 900; // Zeitfenster und Sperrdauer: 15 Minuten
const LOGIN_GESPERRT = 'Zu viele falsche Anmeldeversuche. Bitte in %d Minuten erneut versuchen.';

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

// KONTO-SCHLÜSSEL für die Zählung pro Konto: die Nummer des Kontos, ohne Konto die eingegebene E-Mail.
// Nicht die eingegebene E-Mail allein: Die Datenbank vergleicht ohne Akzente und findet das Konto
// opfer@example.ch auch mit „öpfer@…“ oder „opfer@exämple…“ – jede Schreibweise hätte sonst eigene Versuche.
function login_konto(array|false $user, string $email): string {
  return $user ? 'nr:' . (int) $user['user_id'] : $email;
}

// Zähler-Dateien mit ihrer Grenze: IP-Adresse und (wenn angegeben) Konto
function login_bremse_dateien(?string $konto): array {
  $dateien = [[login_bremse_datei('ip', $_SERVER['REMOTE_ADDR'] ?? ''), LOGIN_MAX_FEHLER_IP]];
  if ($konto !== null) $dateien[] = [login_bremse_datei('email', $konto), LOGIN_MAX_FEHLER_EMAIL];
  return $dateien;
}

// ZÄHLER UNTER SPERRE (flock): Gleichzeitige Anfragen warten kurz aufeinander (nur Lesen und Schreiben, nicht
// während der Passwort-Prüfung). Ohne Sperre lesen viele gleichzeitige Rateversuche alle denselben alten Stand
// und kommen an der Grenze vorbei (Test: 29 von 40 statt 10).
// $dateien: [[datei, max], …]. Ist bei keiner Datei die Grenze erreicht und $zaehlen = true, kommt der
// Zeitpunkt jetzt in alle Dateien. Antwort: Wartezeit in Sekunden (Grenze erreicht, nichts gezählt) oder 0.
// AUSFALL: Datei nicht zu öffnen → nur diese Datei bremst nicht (Fehler im Log).
function bremse_pruefen_und_zaehlen(array $dateien, bool $zaehlen): int {
  $offen = [];
  foreach ($dateien as [$datei, $max]) {
    if (!$zaehlen && !is_file($datei)) continue; // nichts gezählt, nichts anzulegen
    $griff = @fopen($datei, 'c+');
    if ($griff === false || !flock($griff, LOCK_EX)) {
      error_log('Anmelde-Bremse: Datei nicht schreibbar: ' . $datei);
      continue;
    }
    $offen[] = [$griff, zeiten_im_fenster((string) stream_get_contents($griff)), $max];
  }
  $warten = 0;
  foreach ($offen as [, $zeiten, $max]) $warten = max($warten, bremse_wartezeit($zeiten, $max));
  foreach ($offen as [$griff, $zeiten]) {
    if ($zaehlen && $warten === 0) bremse_schreiben($griff, [...$zeiten, time()]);
    flock($griff, LOCK_UN);
    fclose($griff);
  }
  return $warten;
}

// Zeitpunkte aus dem Dateiinhalt, nur die im Zeitfenster (ältere fallen weg)
function zeiten_im_fenster(string $text): array {
  $grenze = time() - LOGIN_SPERRE_SEKUNDEN;
  return array_values(array_filter(array_map('intval', explode(',', $text)), fn($t) => $t > $grenze));
}

// Sekunden, bis wieder ein Versuch frei ist; 0 = Grenze nicht erreicht
function bremse_wartezeit(array $zeiten, int $max): int {
  if (count($zeiten) < $max) return 0;
  sort($zeiten);
  return max(1, $zeiten[count($zeiten) - $max] + LOGIN_SPERRE_SEKUNDEN - time());
}

function bremse_schreiben($griff, array $zeiten): void {
  ftruncate($griff, 0);
  rewind($griff);
  fwrite($griff, implode(',', $zeiten));
  fflush($griff);
}

// Wartezeit > 0: 429 mit $meldung (%d = Minuten) senden und Skript beenden.
function bremse_sperre_melden(int $warten, string $meldung): void {
  if ($warten > 0) json_response(['error' => sprintf($meldung, (int) ceil($warten / 60))], 429);
}

// Gesperrt? Dann 429 mit Wartezeit senden. Zählt nichts. $konto = null prüft nur die IP-Adresse
// (Registrierung, „Passwort vergessen“).
function login_bremse_pruefen(?string $konto): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen(login_bremse_dateien($konto), false), LOGIN_GESPERRT);
}

// SHOP- UND ADMIN-LOGIN: Versuch VOR der Passwort-Prüfung zählen (gesperrt → 429). So werden auch viele
// gleichzeitige Versuche alle gezählt. Stimmt das Passwort, nimmt login_erfolgreich() den Versuch zurück.
function login_versuch_zaehlen(string $konto): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen(login_bremse_dateien($konto), true), LOGIN_GESPERRT);
  if (random_int(1, LOGIN_AUFRAEUMEN_JEDES) === 1) login_bremse_aufraeumen();
}

// Richtiges Passwort: Versuche dieses Kontos vergessen und den eben gezählten Versuch der IP-Adresse
// zurücknehmen (viele richtige Anmeldungen hinter einer Schul-IP sperren niemanden).
function login_erfolgreich(string $konto): void {
  login_fehler_vergessen($konto);
  $griff = @fopen(login_bremse_datei('ip', $_SERVER['REMOTE_ADDR'] ?? ''), 'c+');
  if ($griff === false || !flock($griff, LOCK_EX)) return;
  $zeiten = zeiten_im_fenster((string) stream_get_contents($griff));
  array_pop($zeiten); // der jüngste Eintrag (gleiche Sekunde wie dieser Versuch, welcher genau, ist egal)
  bremse_schreiben($griff, $zeiten);
  flock($griff, LOCK_UN);
  fclose($griff);
}

// Fehlversuch nachträglich zählen. $konto = null zählt nur für die IP-Adresse
// (Registrierung mit vergebener E-Mail, falscher Schlüssel bei „Passwort vergessen“).
function login_fehler_merken(?string $konto): void {
  $ohne_grenze = array_map(fn($d) => [$d[0], PHP_INT_MAX], login_bremse_dateien($konto));
  bremse_pruefen_und_zaehlen($ohne_grenze, true);
  if (random_int(1, LOGIN_AUFRAEUMEN_JEDES) === 1) login_bremse_aufraeumen();
}

// EIGENE GRENZE für eine Aktion (z. B. „Passwort vergessen“ pro IP): höchstens $max Mal im Zeitfenster
// LOGIN_SPERRE_SEKUNDEN, sonst 429 mit $meldung. Zählt jeden erlaubten Aufruf. Gleiche Dateien und
// gleiches Aufräumen wie die Anmelde-Bremse; fällt das Schreiben aus, wird nur nicht gebremst.
function bremse_zaehlen(string $art, string $wert, int $max, string $meldung): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen([[login_bremse_datei($art, $wert), $max]], true), $meldung);
}

// DATENSPARSAMKEIT: abgelaufene Zähler-Dateien löschen (bei etwa jedem LOGIN_AUFRAEUMEN_JEDES-ten Versuch
// und bei privacy_cleanup(), damit sie auch ohne weitere Versuche verschwinden).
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

// Richtiges Passwort oder neues Passwort gesetzt: Fehlversuche dieses Kontos vergessen (die IP-Zählung bleibt).
function login_fehler_vergessen(string $konto): void {
  $datei = login_bremse_datei('email', $konto);
  if (is_file($datei)) @unlink($datei);
}
