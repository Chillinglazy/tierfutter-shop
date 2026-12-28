<?php
// Tierfutter-Shop – Anmelde-Bremse: Schutz vor Passwort-Raten (Shop-Login, Admin-Login, Registrierung).
// Wird von includes/config.php eingebunden (nur Konstanten und Funktionen, kein Ablauf).
// Braucht aus config.php json_response() und DB_NAME/DB_PASS (Schlüssel für die Dateinamen).

// ANMELDE-BREMSE (Schutz vor Passwort-Raten): Nach zu vielen falschen Passwörtern ist die Anmeldung
// für eine Weile gesperrt – pro Konto (Raten eines Kontos) und pro IP-Adresse (viele Konten).
// Gespeichert werden nur Zeitpunkte, in Dateien im Temp-Ordner des Servers; der Dateiname ist ein
// HMAC aus IP bzw. Konto (nicht zurückrechenbar). Nach LOGIN_SPERRE_SEKUNDEN zählen die Versuche nicht mehr.
// AUSFALL: Kann der Server nicht schreiben, wird nur nicht gebremst (Fehler im Log), die Anmeldung geht.
//
// ABLAUF FÜR DIE AUFRUFER (in dieser Reihenfolge):
// - Shop- und Admin-Login: $konto = login_konto() → login_versuch_zaehlen($konto) zählt VOR der Passwort-Prüfung
//   (gesperrt → 429) → Passwort falsch: nichts weiter, der Versuch ist schon gezählt;
//   Passwort richtig: login_erfolgreich($konto).
// - Registrierung und „Passwort vergessen“ (nur IP-Adresse): login_bremse_pruefen(null) zählt nichts →
//   bei einem Fehlversuch login_fehler_merken(null). Neues Passwort gesetzt: login_fehler_vergessen($konto).
// - Eigene Grenze für eine Aktion (z. B. Links, neue Konten, Support-Anfragen oder -Antworten pro IP): bremse_zaehlen().
const LOGIN_MAX_FEHLER_EMAIL = 10; // falsche Passwörter pro Konto im Zeitfenster
const LOGIN_MAX_FEHLER_IP = 100;   // falsche Passwörter pro IP-Adresse (hoch: in einer Schule teilen sich viele Geräte eine IP)
const LOGIN_SPERRE_SEKUNDEN = 900; // Zeitfenster und Sperrdauer: 15 Minuten
const LOGIN_GESPERRT = 'Zu viele falsche Anmeldeversuche. Bitte in %d Minuten erneut versuchen.';
// Aufräumen abgelaufener Zähler-Dateien höchstens einmal pro Minute (siehe login_bremse_aufraeumen)
const LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN = 60;
const LOGIN_AUFRAEUMEN_MARKE = 'zuletzt-aufgeraeumt'; // kein HMAC-Name, fällt nie mit einem Zähler zusammen

// AUFRUFE AUS DEN ENDPUNKTEN

// KONTO-SCHLÜSSEL für die Zählung pro Konto: die Nummer des Kontos, ohne Konto die eingegebene E-Mail.
// Nicht die eingegebene E-Mail allein: Die Datenbank vergleicht ohne Akzente und findet das Konto
// opfer@example.ch auch mit „öpfer@…“ oder „opfer@exämple…“ – jede Schreibweise hätte sonst eigene Versuche.
function login_konto(array|false $user, string $email): string {
  return $user ? 'nr:' . (int) $user['user_id'] : $email;
}

// SHOP- UND ADMIN-LOGIN: Versuch VOR der Passwort-Prüfung zählen (gesperrt → 429). So werden auch viele
// gleichzeitige Versuche alle gezählt. Stimmt das Passwort, nimmt login_erfolgreich() den Versuch zurück.
function login_versuch_zaehlen(string $konto): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen(login_bremse_dateien($konto), true), LOGIN_GESPERRT);
  login_bremse_aufraeumen();
}

// Richtiges Passwort: Versuche dieses Kontos vergessen und den eben gezählten Versuch der IP-Adresse
// zurücknehmen (viele richtige Anmeldungen hinter einer Schul-IP sperren niemanden).
function login_erfolgreich(string $konto): void {
  login_fehler_vergessen($konto);
  $zaehler = bremse_oeffnen(login_bremse_ip_datei());
  if ($zaehler === null) return;
  [$griff, $zeiten] = $zaehler;
  array_pop($zeiten); // der jüngste Eintrag (gleiche Sekunde wie dieser Versuch, welcher genau, ist egal)
  bremse_schreiben($griff, $zeiten);
  bremse_schliessen($griff);
}

// Gesperrt? Dann 429 mit Wartezeit senden. Zählt nichts. $konto = null prüft nur die IP-Adresse
// (Registrierung, „Passwort vergessen“).
function login_bremse_pruefen(?string $konto): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen(login_bremse_dateien($konto), false), LOGIN_GESPERRT);
}

// Fehlversuch nachträglich zählen (ohne Grenze, gesperrt wird erst beim nächsten login_bremse_pruefen).
// $konto = null zählt nur für die IP-Adresse (Registrierung mit vergebener E-Mail, falscher Schlüssel
// bei „Passwort vergessen“).
function login_fehler_merken(?string $konto): void {
  $ohne_grenze = array_map(fn($d) => [$d[0], PHP_INT_MAX], login_bremse_dateien($konto));
  bremse_pruefen_und_zaehlen($ohne_grenze, true);
  login_bremse_aufraeumen();
}

// Richtiges Passwort oder neues Passwort gesetzt: Fehlversuche dieses Kontos vergessen (die IP-Zählung bleibt).
function login_fehler_vergessen(string $konto): void {
  $datei = login_bremse_datei('email', $konto);
  if (is_file($datei)) @unlink($datei);
}

// EIGENE GRENZE für eine Aktion (z. B. „Passwort vergessen“ pro IP): höchstens $max Mal im Zeitfenster
// LOGIN_SPERRE_SEKUNDEN, sonst 429 mit $meldung. Zählt jeden erlaubten Aufruf. Gleiche Dateien und
// gleiches Aufräumen wie die Anmelde-Bremse; fällt das Schreiben aus, wird nur nicht gebremst.
function bremse_zaehlen(string $art, string $wert, int $max, string $meldung): void {
  bremse_sperre_melden(bremse_pruefen_und_zaehlen([[login_bremse_datei($art, $wert), $max]], true), $meldung);
}

// Wartezeit > 0: 429 mit $meldung (%d = Minuten) senden und Skript beenden.
function bremse_sperre_melden(int $warten, string $meldung): void {
  if ($warten > 0) json_response(['error' => sprintf($meldung, (int) ceil($warten / 60))], 429);
}

// ZÄHLER-DATEIEN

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

function login_bremse_ip_datei(): string {
  return login_bremse_datei('ip', ip_anschluss());
}

// ADRESSE FÜR GRENZEN PRO IP: Ein IPv6-Anschluss hat 2^64 Adressen (die ersten 8 Bytes = Netz /64 sind fest,
// den Rest wählt das Gerät frei). Darum zählt das Netz, z. B. 2001:db8:1:2::, sonst hätte ein Angreifer mit jeder
// neuen Adresse frische Versuche. IPv4 bleibt ganz, auch wenn der Server sie als ::ffff:203.0.113.7 meldet.
// Nur REMOTE_ADDR: Kopfzeilen wie X-Forwarded-For kann jeder selbst schreiben.
const IPV6_NETZ_BYTES = 8;
const IPV4_IN_IPV6 = "\0\0\0\0\0\0\0\0\0\0\xFF\xFF"; // Anfang von ::ffff:a.b.c.d
function ip_anschluss(): string {
  $ip = $_SERVER['REMOTE_ADDR'] ?? '';
  $bytes = (string) @inet_pton($ip); // 4 Bytes = IPv4, 16 = IPv6, leer = keine Adresse
  if (strlen($bytes) !== 16) return $ip;
  if (str_starts_with($bytes, IPV4_IN_IPV6)) return inet_ntop(substr($bytes, strlen(IPV4_IN_IPV6)));
  return inet_ntop(str_pad(substr($bytes, 0, IPV6_NETZ_BYTES), 16, "\0"));
}

// Zähler-Dateien mit ihrer Grenze: IP-Adresse und (wenn angegeben) Konto
function login_bremse_dateien(?string $konto): array {
  $dateien = [[login_bremse_ip_datei(), LOGIN_MAX_FEHLER_IP]];
  if ($konto !== null) $dateien[] = [login_bremse_datei('email', $konto), LOGIN_MAX_FEHLER_EMAIL];
  return $dateien;
}

// ZÄHLER UNTER SPERRE (flock): Gleichzeitige Anfragen warten kurz aufeinander (nur Lesen und Schreiben, nicht
// während der Passwort-Prüfung). Ohne Sperre lesen viele gleichzeitige Rateversuche alle denselben alten Stand
// und kommen an der Grenze vorbei (Test: 29 von 40 statt 10).
// $dateien: [[datei, max], …]. Ist bei keiner Datei die Grenze erreicht und $zaehlen = true, kommt der
// Zeitpunkt jetzt in alle Dateien. Antwort: Wartezeit in Sekunden (Grenze erreicht, nichts gezählt) oder 0.
function bremse_pruefen_und_zaehlen(array $dateien, bool $zaehlen): int {
  $offen = [];
  foreach ($dateien as [$datei, $max]) {
    if (!$zaehlen && !is_file($datei)) continue; // nichts gezählt, nichts anzulegen
    $zaehler = bremse_oeffnen($datei);
    if ($zaehler !== null) $offen[] = [...$zaehler, $max];
  }
  $warten = 0;
  foreach ($offen as [, $zeiten, $max]) $warten = max($warten, bremse_wartezeit($zeiten, $max));
  foreach ($offen as [$griff, $zeiten]) {
    if ($zaehlen && $warten === 0) bremse_schreiben($griff, [...$zeiten, time()]);
    bremse_schliessen($griff);
  }
  return $warten;
}

// Zähler-Datei gesperrt öffnen: [Griff, Zeitpunkte im Zeitfenster]. Wieder freigeben mit bremse_schliessen().
// AUSFALL: Datei nicht zu öffnen → null, diese Datei bremst dann nicht (Fehler im Log).
function bremse_oeffnen(string $datei): ?array {
  $griff = @fopen($datei, 'c+');
  if ($griff !== false && flock($griff, LOCK_EX)) {
    return [$griff, zeiten_im_fenster((string) stream_get_contents($griff))];
  }
  if ($griff !== false) fclose($griff);
  error_log('Anmelde-Bremse: Datei nicht schreibbar: ' . $datei);
  return null;
}

function bremse_schliessen($griff): void {
  flock($griff, LOCK_UN);
  fclose($griff);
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

// DATENSPARSAMKEIT: abgelaufene Zähler-Dateien löschen. Aufrufer: jeder gezählte Fehlversuch (oben) und
// privacy_cleanup(), damit sie auch ohne weitere Versuche verschwinden.
// TEMPO: Das Durchsehen kostet pro Datei eine Abfrage beim Dateisystem (bei einem Angriff mit vielen IP-Adressen
// Tausende Dateien, gemessen 20 000 Dateien ≈ 5 s). Darum höchstens einmal pro LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN für
// alle Besucher zusammen; die Marken-Datei merkt sich den letzten Durchgang. Abgelaufene Zeitpunkte zählen ohnehin
// nicht mehr (zeiten_im_fenster), eine abgelaufene Datei bleibt so höchstens eine Pause länger liegen.
function login_bremse_aufraeumen(): void {
  $marke = login_bremse_ordner() . '/' . LOGIN_AUFRAEUMEN_MARKE;
  if (@filemtime($marke) > time() - LOGIN_AUFRAEUMEN_PAUSE_SEKUNDEN) return; // letzter Durchgang vor kurzem
  @touch($marke); // zuerst die Marke: gleichzeitige Besucher gehen nicht auch noch durch alle Dateien
  foreach (glob(login_bremse_ordner() . '/*') ?: [] as $datei) {
    if (@filemtime($datei) < time() - LOGIN_SPERRE_SEKUNDEN) @unlink($datei);
  }
}
