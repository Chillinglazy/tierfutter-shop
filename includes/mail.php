<?php
// Tierfutter-Shop – E-Mail senden (nur für „Passwort vergessen“, api/konto/passwort.php).
// Nur Konstanten und Funktionen. Braucht aus config.php is_valid_email() und die Werte aus config.local.php.
//
// EINSTELLUNGEN in includes/config.local.php:
//   MAIL_FROM     Absender, z. B. 'Tierfutter-Shop <tierfutter-shop@alwaysdata.net>' (bei alwaysdata eine
//                 Adresse aus Emails → Addresses). Fehlt sie, ist „Passwort vergessen“ ausgeschaltet.
//   SITE_URL      Adresse des Shops für den Link in der E-Mail (Standard unten). Nie aus der Anfrage
//                 (Host-Kopfzeile) bauen: Ein Angreifer könnte sonst Links auf seine eigene Seite schicken lassen.
//   MAIL_TEST_DIR nur für Tests: E-Mails als Datei in diesen Ordner schreiben statt senden.
if (!defined('SITE_URL')) define('SITE_URL', 'https://tierfutter-shop.alwaysdata.net');

function mail_ready(): bool {
  return defined('MAIL_TEST_DIR') || (defined('MAIL_FROM') && sender_address() !== null);
}

// Reine Adresse aus MAIL_FROM ('Name <a@b.ch>' oder 'a@b.ch'), null = ungültig eingetragen.
// alwaysdata verlangt, dass der technische Absender (Envelope-From, Parameter -f) zum sichtbaren From passt.
function sender_address(): ?string {
  $address = preg_match('/<([^<>]+)>\s*$/', MAIL_FROM, $m) ? $m[1] : trim(MAIL_FROM);
  return is_valid_email($address) ? $address : null;
}

// Nur-Text-E-Mail senden. false = konnte nicht gesendet werden (Grund im Log).
// $to muss vorher mit is_valid_email() geprüft sein (keine Zeilenumbrüche → keine fremden Kopfzeilen).
// Zweite Sicherung, falls ein späterer Aufrufer das vergisst: Steuerzeichen in Empfänger/Betreff → nicht senden.
function send_mail(string $to, string $subject, string $text): bool {
  if (preg_match('/[\x00-\x1F\x7F]/', $to . $subject)) {
    error_log('E-Mail nicht gesendet: Steuerzeichen in Empfänger oder Betreff.');
    return false;
  }
  if (defined('MAIL_TEST_DIR')) return write_test_mail($to, $subject, $text);
  $headers = [
    'From' => MAIL_FROM,
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
  ];
  // -f: Envelope-From = sichtbarer Absender (geprüfte Adresse, darum sicher als sendmail-Parameter)
  $sent = mail($to, mb_encode_mimeheader($subject, 'UTF-8'), $text, $headers, '-f' . sender_address());
  if (!$sent) error_log('E-Mail an ' . $to . ' konnte nicht gesendet werden.');
  return $sent;
}

// TESTS: E-Mail als Datei <zeitstempel>-<empfänger>.txt ablegen, die Tests lesen den Link daraus.
function write_test_mail(string $to, string $subject, string $text): bool {
  if (!is_dir(MAIL_TEST_DIR)) @mkdir(MAIL_TEST_DIR, 0700, true);
  $file = MAIL_TEST_DIR . '/' . sprintf('%.4f', microtime(true)) . '-' . preg_replace('/[^a-z0-9@._-]/', '_', $to) . '.txt';
  return file_put_contents($file, "An: $to\nBetreff: $subject\n\n$text") !== false;
}
