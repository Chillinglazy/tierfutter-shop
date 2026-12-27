<?php
// PASSWORT VERGESSEN: Einmal-Link per E-Mail anfordern und damit ein neues Passwort setzen.
// POST {action:"anfordern", email}        → immer dieselbe Antwort (verrät nicht, ob es das Konto gibt)
// POST {action:"setzen", token, password} → neues Passwort; der Link gilt danach nicht mehr
// Sicherheit: Schlüssel 64 Zeichen Zufall, in der Datenbank nur als SHA-256, 60 Minuten gültig, nur einmal;
// höchstens 3 Links pro Stunde und Konto und 20 Anforderungen pro IP in 15 Minuten; falsche Schlüssel zählen
// für die Anmelde-Bremse (IP). Die E-Mail enthält keinen Text aus dem Konto (der Name ist frei wählbar).
require __DIR__ . '/../../includes/config.php';
require __DIR__ . '/../../includes/mail.php';

const RESET_MINUTEN = 60;
const RESET_MAX_PRO_STUNDE = 3;
// Anforderungen pro IP-Adresse im Zeitfenster der Anmelde-Bremse (LOGIN_SPERRE_SEKUNDEN = 15 Minuten).
// Gegen Spam: Sonst könnte eine IP an beliebig viele Konten Links schicken lassen (Registrieren prüft die
// Adresse nicht). Ehrliche Kunden brauchen 1–2 Anforderungen, auch eine Schulklasse an einer IP kommt kaum auf 20.
const RESET_MAX_PRO_IP = 20;
const RESET_TOKEN_MUSTER = '/^[a-f0-9]{64}$/';
const RESET_GESENDET = 'Falls es zu dieser E-Mail-Adresse ein Konto gibt, haben wir dir einen Link geschickt. Er gilt '
  . RESET_MINUTEN . ' Minuten. Schau auch im Spam-Ordner nach.';
const RESET_UNGUELTIG = 'Dieser Link ist ungültig oder abgelaufen. Bitte fordere einen neuen an.';
const RESET_AUS = 'Passwort zurücksetzen ist gerade nicht möglich. Bitte schreib uns über den Support (Kategorie Konto).';

function reset_count_last_hour(PDO $pdo, int $userId): int {
  if (USE_PROCEDURES) {
    return (int) ((db_call($pdo, 'sp_passwort_reset_anzahl(?)', [$userId])[0] ?? [])[0]['anzahl'] ?? 0);
  }
  $stmt = $pdo->prepare('SELECT COUNT(*) FROM password_resets WHERE user_id = ? AND created_at > NOW() - INTERVAL 1 HOUR');
  $stmt->execute([$userId]);
  return (int) $stmt->fetchColumn();
}

// Neuen Link anlegen; zurück kommt der Schlüssel für die E-Mail (gespeichert wird nur sein SHA-256).
function create_reset(PDO $pdo, int $userId): string {
  $token = bin2hex(random_bytes(32));
  $hash = hash('sha256', $token);
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_passwort_reset_anlegen(?, ?, ?)', [$userId, $hash, RESET_MINUTEN]);
    return $token;
  }
  $pdo->prepare('DELETE FROM password_resets WHERE user_id = ? AND expires_at < NOW()')->execute([$userId]);
  $pdo->prepare('INSERT INTO password_resets (user_id, token_hash, expires_at) VALUES (?, ?, NOW() + INTERVAL ? MINUTE)')
    ->execute([$userId, $hash, RESET_MINUTEN]);
  return $token;
}

// Ohne Namen des Kontos: Wer ein Konto mit fremder E-Mail-Adresse registriert, könnte sonst über den Namen
// eigenen Text (z. B. einen Phishing-Link) in eine echte E-Mail des Shops schmuggeln.
function reset_mail_text(string $token): string {
  return "Hallo\n\n"
    . "Du hast ein neues Passwort für deinen Tierfutter-Shop angefordert. Über diesen Link kannst du es setzen:\n\n"
    . SITE_URL . '/#passwort-neu=' . $token . "\n\n"
    . "Der Link gilt " . RESET_MINUTEN . " Minuten und nur einmal.\n"
    . "Warst du das nicht? Dann ignoriere diese E-Mail, dein Passwort bleibt unverändert.\n\n"
    . "Freundliche Grüsse\nTierfutter-Shop, Bargen\n";
}

// Link einlösen: Passwort setzen und alle Links des Users löschen. false = ungültig oder abgelaufen.
// Gleicher Ablauf wie sp_passwort_reset_einloesen (eine Transaktion, bei Fehler zurückrollen).
function redeem_reset(PDO $pdo, string $token, string $passwordHash): array|false {
  $tokenHash = hash('sha256', $token);
  if (USE_PROCEDURES) {
    return (db_call($pdo, 'sp_passwort_reset_einloesen(?, ?)', [$tokenHash, $passwordHash])[0] ?? [])[0] ?? false;
  }
  $pdo->beginTransaction();
  try {
    $stmt = $pdo->prepare('SELECT user_id FROM password_resets WHERE token_hash = ? AND expires_at > NOW() FOR UPDATE');
    $stmt->execute([$tokenHash]);
    $userId = $stmt->fetchColumn();
    if ($userId !== false) {
      $pdo->prepare('UPDATE users SET password_hash = ? WHERE user_id = ?')->execute([$passwordHash, $userId]);
      $pdo->prepare('DELETE FROM password_resets WHERE user_id = ?')->execute([$userId]);
    }
    $pdo->commit();
  } catch (Throwable $e) {
    if ($pdo->inTransaction()) $pdo->rollBack();
    throw $e;
  }
  if ($userId === false) return false;
  $stmt = $pdo->prepare('SELECT user_id, email FROM users WHERE user_id = ?');
  $stmt->execute([$userId]);
  return $stmt->fetch();
}

// ANFORDERN: Gibt es das Konto und ist die Grenze nicht erreicht, wird eine E-Mail geschickt.
// Die Antwort ist in jedem Fall dieselbe (ausser die E-Mail lässt sich gerade nicht senden).
function request_reset(PDO $pdo, array $data): never {
  if (!mail_ready()) {
    if (defined('MAIL_FROM')) error_log('Passwort vergessen: MAIL_FROM in config.local.php ist ungültig eingetragen.');
    json_response(['error' => RESET_AUS], 503);
  }
  $email = strtolower(trim((string) ($data['email'] ?? '')));
  if (!is_valid_email($email)) json_response(['error' => EMAIL_INVALID], 422);
  login_bremse_pruefen(null);
  bremse_zaehlen('reset-ip', ip_anschluss(), RESET_MAX_PRO_IP,
    'Zu viele Anfragen für ein neues Passwort. Bitte in %d Minuten erneut versuchen.');
  $user = find_user($pdo, $email);
  // db_sperre: gleichzeitige Anfragen für dasselbe Konto nacheinander, sonst gehen mehr E-Mails hinaus als erlaubt
  if ($user && db_sperre($pdo, 'reset|' . $user['user_id'])
      && reset_count_last_hour($pdo, (int) $user['user_id']) < RESET_MAX_PRO_STUNDE) {
    $token = create_reset($pdo, (int) $user['user_id']);
    if (!send_mail($email, 'Neues Passwort für den Tierfutter-Shop', reset_mail_text($token))) {
      json_response(['error' => 'Die E-Mail konnte gerade nicht gesendet werden. Bitte versuche es später nochmals oder schreib uns über den Support (Kategorie Konto).'], 503);
    }
  }
  json_response(['ok' => true, 'message' => RESET_GESENDET]);
}

// SETZEN: Schlüssel aus dem Link + neues Passwort.
function set_new_password(PDO $pdo, array $data): never {
  $token = (string) ($data['token'] ?? '');
  $password = (string) ($data['password'] ?? '');
  login_bremse_pruefen(null);
  if (!is_valid_password($password)) {
    json_response(['error' => PASSWORD_INVALID], 422);
  }
  $user = preg_match(RESET_TOKEN_MUSTER, $token)
    ? redeem_reset($pdo, $token, password_hash($password, PASSWORD_DEFAULT))
    : false;
  if (!$user) {
    login_fehler_merken(null); // Raten von Schlüsseln bremsen
    json_response(['error' => RESET_UNGUELTIG], 400);
  }
  login_fehler_vergessen(login_konto($user, $user['email'])); // Sperre durch fremdes Raten aufheben
  // Alle anderen Sitzungen des Kontos enden (end_session_after_password_change); ist dieser Browser selbst
  // mit dem Konto angemeldet, bleibt er es.
  if ((int) ($_SESSION['user_id'] ?? 0) === (int) $user['user_id']) {
    $_SESSION['password_stamp'] = password_stamp($pdo, (int) $user['user_id'], $user['email']);
  }
  json_response(['ok' => true, 'email' => $user['email']]);
}

$data = read_json_post();
$action = $data['action'] ?? '';
if ($action === 'anfordern') request_reset($pdo, $data);
if ($action === 'setzen') set_new_password($pdo, $data);
json_response(['error' => 'Unbekannte Aktion.'], 400);
