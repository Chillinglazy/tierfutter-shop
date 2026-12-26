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

// Absender-Adresse für sendmail -f: bewusst enger als is_valid_email() (keine Anführungszeichen, | & ` usw.),
// damit die Shell beim Aufruf von sendmail nichts daran verändert. Gilt nur für MAIL_FROM aus config.local.php.
const SENDER_ADDRESS_PATTERN = '/^[A-Za-z0-9][A-Za-z0-9._+-]*@[A-Za-z0-9][A-Za-z0-9.-]*$/';

function mail_ready(): bool {
  return defined('MAIL_TEST_DIR') || sender_address() !== null;
}

// Reine Adresse aus MAIL_FROM ('Name <a@b.ch>' oder 'a@b.ch'), null = fehlt oder ungültig eingetragen
// (auch Zeilenumbrüche im Namen: PHP würde die From-Kopfzeile sonst mit einem Fehler ablehnen).
// alwaysdata verlangt, dass der technische Absender (Envelope-From, Parameter -f) zum sichtbaren From passt.
function sender_address(): ?string {
  if (!defined('MAIL_FROM') || !is_string(MAIL_FROM) || preg_match('/[\x00-\x1F\x7F]/', MAIL_FROM)) return null;
  $address = preg_match('/<([^<>]+)>\s*$/', MAIL_FROM, $m) ? $m[1] : trim(MAIL_FROM);
  return is_valid_email($address) && preg_match(SENDER_ADDRESS_PATTERN, $address) ? $address : null;
}

// From-Kopfzeile: Name mit Umlauten wird kodiert (=?UTF-8?…?=), sonst zeigen manche Programme Zeichensalat.
function from_header(string $address): string {
  $name = trim(preg_replace('/<[^<>]*>\s*$/', '', MAIL_FROM));
  if ($name === '' || $name === $address) return $address;
  return mb_encode_mimeheader($name, 'UTF-8') . ' <' . $address . '>';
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
  $from = sender_address();
  if ($from === null) {
    error_log('E-Mail nicht gesendet: MAIL_FROM in config.local.php fehlt oder ist ungültig.');
    return false;
  }
  $headers = [
    'From' => from_header($from),
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
  ];
  // -f: Envelope-From = sichtbarer Absender (geprüfte Adresse, darum sicher als sendmail-Parameter)
  $sent = mail($to, mb_encode_mimeheader($subject, 'UTF-8'), $text, $headers, '-f' . $from);
  if (!$sent) error_log('E-Mail an ' . $to . ' konnte nicht gesendet werden.');
  return $sent;
}

// TESTS: E-Mail als Datei <zeitstempel>-<empfänger>.txt ablegen, die Tests lesen den Link daraus.
function write_test_mail(string $to, string $subject, string $text): bool {
  if (!is_dir(MAIL_TEST_DIR)) @mkdir(MAIL_TEST_DIR, 0700, true);
  $file = MAIL_TEST_DIR . '/' . sprintf('%.4f', microtime(true)) . '-' . preg_replace('/[^a-z0-9@._-]/', '_', $to) . '.txt';
  return file_put_contents($file, "An: $to\nBetreff: $subject\n\n$text") !== false;
}
