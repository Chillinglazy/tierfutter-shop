<?php
// Tierfutter-Shop – Datenschutz: Löschfristen für IP-Adressen (Login-Protokoll, Support) und abgelaufene Passwort-Links.
// Wird von includes/config.php eingebunden (nur Konstanten und Funktionen, kein Ablauf).
// Braucht aus config.php db_call()/USE_PROCEDURES und aus anmelde_bremse.php login_bremse_aufraeumen().

// DATENSCHUTZ-FRISTEN (stehen auch in datenschutz.html): IP-Adressen nur so lange wie nötig.
const LOGIN_LOG_AUFBEWAHRUNG_MONATE = 6; // Login-Protokoll (Zeitpunkt + IP) danach löschen
const SUPPORT_IP_AUFBEWAHRUNG_TAGE = 1;  // IP einer Support-Anfrage danach leeren (Spam-Grenze braucht nur 1 Stunde)

// Alte Login-Einträge löschen, alte Support-IPs leeren, abgelaufene Zähler der Anmelde-Bremse löschen. Aufrufer:
// log_in(), neue Support-Anfrage (api/support/tickets.php), Admin-Liste der Support-Anfragen (api/admin/support.php)
// und einmal pro Besuch privacy_cleanup_once_per_visit() (api/konto/session.php).
// Fehler (z. B. Prozedur online noch nicht eingespielt) landen nur im Log: Login und Support laufen weiter.
function privacy_cleanup(PDO $pdo): void {
  cleanup_step('Login-Protokoll', fn() => delete_old_logins($pdo));
  cleanup_step('Support-IP', fn() => clear_old_support_ips($pdo));
  cleanup_step('Passwort-Links', fn() => delete_expired_resets($pdo));
  login_bremse_aufraeumen();
}

// Damit die Fristen auch greifen, wenn wochenlang niemand sich anmeldet (nur Gäste):
// einmal pro Browser-Sitzung beim Laden der Seite (api/konto/session.php) aufräumen.
function privacy_cleanup_once_per_visit(PDO $pdo): void {
  if (!empty($_SESSION['privacy_cleanup_done'])) return;
  $_SESSION['privacy_cleanup_done'] = true;
  privacy_cleanup($pdo);
}

function delete_old_logins(PDO $pdo): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_login_log_aufraeumen(?)', [LOGIN_LOG_AUFBEWAHRUNG_MONATE]);
    return;
  }
  $pdo->prepare('DELETE FROM login_log WHERE login_at < NOW() - INTERVAL ? MONTH')
    ->execute([LOGIN_LOG_AUFBEWAHRUNG_MONATE]);
}

function clear_old_support_ips(PDO $pdo): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_ip_leeren(?)', [SUPPORT_IP_AUFBEWAHRUNG_TAGE]);
    return;
  }
  $pdo->prepare('UPDATE support_tickets SET ip_address = NULL
    WHERE ip_address IS NOT NULL AND created_at < NOW() - INTERVAL ? DAY')
    ->execute([SUPPORT_IP_AUFBEWAHRUNG_TAGE]);
}

// Abgelaufene Links von „Passwort vergessen“ löschen (gelten nur 60 Minuten).
function delete_expired_resets(PDO $pdo): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_passwort_reset_aufraeumen()');
    return;
  }
  $pdo->exec('DELETE FROM password_resets WHERE expires_at < NOW()');
}

// Ein Aufräum-Schritt: DB-Fehler nur ins Log schreiben, damit Login und Support weiterlaufen.
function cleanup_step(string $label, callable $step): void {
  try {
    $step();
  } catch (PDOException $e) {
    error_log("Datenschutz-Aufräumen ($label) fehlgeschlagen: " . $e->getMessage());
  }
}
