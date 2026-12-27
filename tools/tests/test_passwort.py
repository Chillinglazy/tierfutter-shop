"""Tests „Passwort vergessen“ (api/konto/passwort.php): Link anfordern, E-Mail lesen, neues Passwort setzen.
Die Testserver schreiben E-Mails als Datei statt sie zu senden: in ihrer config.local.php steht
const MAIL_TEST_DIR = '<ordner>'; denselben Ordner bekommen die Tests über TEST_MAIL_DIR.
Ohne TEST_MAIL_DIR werden diese Tests übersprungen."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
from hilfe import Api, PASSWORT, PHP, PHP_INI, WARTE_MS, fremde_ip, im_browser_registrieren, neue_email, neues_konto
from test_admin import ADMIN_EMAIL, ADMIN_PASSWORT, admin_api
from test_sicherheit import APACHE, LOGIN_MAX_FEHLER_EMAIL, SALVE_ANFRAGEN, salve

MAIL_DIR = os.environ.get('TEST_MAIL_DIR', '')
# Kopie mit eigener Anmelde-Bremse (eigener Zähler-Ordner, siehe test_sicherheit.py): Der Test der IP-Grenze
# verbraucht dort alle Anforderungen, die anderen Tests auf den --url-Servern bleiben davon unberührt.
LEERLAUF = os.environ.get('TEST_LEERLAUF_URL', '').rstrip('/')
NEUES_PASSWORT = 'neuesPasswort9'
RESET_MAX_PRO_STUNDE = 3            # gleich wie in api/konto/passwort.php
RESET_SALVEN = 5                    # Durchgänge im Test mit gleichzeitigen Anfragen
RESET_MAX_PRO_IP = 20               # gleich wie in api/konto/passwort.php (pro 15 Minuten)
LINK = re.compile(r'(https?://\S+)/#passwort-neu=([a-f0-9]{64})')
TEXT_TYP = re.compile(r'\b(?:VAR)?CHAR\(\d+\)|\bTEXT\b')
SORTIERUNG = ' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci'
SCROLL_MAX_MS = 3000                # so lange darf das weiche Scrollen zum Support-Formular dauern
PROZEDUREN = Path(__file__).resolve().parents[2] / 'database' / 'procedures.sql'


def mails_an(email):
  """Alle Test-E-Mails an diese Adresse, älteste zuerst."""
  return sorted(Path(MAIL_DIR).glob(f'*-{email}.txt')) if MAIL_DIR else []


def link_aus_mail(email):
  """(Basis-Adresse, Schlüssel) aus der neusten E-Mail an diese Adresse."""
  dateien = mails_an(email)
  assert dateien, f'keine E-Mail an {email}'
  treffer = LINK.search(dateien[-1].read_text(encoding='utf-8'))
  assert treffer, 'kein Link in der E-Mail'
  return treffer.group(1), treffer.group(2)


def anfordern(api, email, header=None):
  return api('konto/passwort.php', {'action': 'anfordern', 'email': email}, header)


def konto_ohne_anmeldung(url):
  """Frisches Konto anlegen, danach abgemeldet (wie jemand, der sein Passwort vergessen hat)."""
  api = Api(url)
  email = neues_konto(api)
  api('konto/logout.php', {})
  return email


def test_passwort_vergessen_ganzer_ablauf(url, browser):
  """Wie ein Mensch: Anmelden → „Passwort vergessen?“ → Link aus der E-Mail öffnen → neues Passwort →
  Anmelden mit dem neuen Passwort. Der Schlüssel verschwindet sofort aus der Adresszeile."""
  if not MAIL_DIR:
    return
  email = konto_ohne_anmeldung(url)
  seite = browser.seite(url)
  seite.click('#loginBtn')
  seite.fill('#email', email)
  seite.click('#forgotBtn')
  assert seite.input_value('#resetEmail') == email, 'E-Mail wurde nicht übernommen'
  seite.click('#resetSubmit')
  seite.wait_for_function("document.getElementById('resetMessage').textContent.includes('Link')")
  _, token = link_aus_mail(email)
  seite.goto(url + '/#passwort-neu=' + token)
  seite.wait_for_function("document.getElementById('resetTitle').textContent.includes('Neues Passwort')")
  assert '#passwort-neu' not in seite.url, 'Schlüssel steht noch in der Adresszeile'
  assert seite.locator('#resetEmailLabel').is_hidden()
  seite.fill('#resetPassword', NEUES_PASSWORT)
  seite.fill('#resetPassword2', NEUES_PASSWORT + 'x')
  seite.click('#resetSubmit')
  assert 'nicht gleich' in seite.inner_text('#resetMessage'), 'ungleiche Passwörter nicht bemerkt'
  seite.fill('#resetPassword2', NEUES_PASSWORT)
  seite.click('#resetSubmit')
  seite.wait_for_selector('#auth[open]')
  assert seite.input_value('#email') == email, 'E-Mail beim Anmelden nicht vorausgefüllt'
  assert 'geändert' in seite.inner_text('#authMessage')
  seite.fill('#password', NEUES_PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_selector('#account:not([hidden])')
  assert not seite.js_fehler, seite.js_fehler


def test_link_gilt_nur_einmal_und_altes_passwort_nicht_mehr(url, browser):
  if not MAIL_DIR:
    return
  api = Api(url)
  email = konto_ohne_anmeldung(url)
  assert anfordern(api, email)[0] == 200
  _, token = link_aus_mail(email)
  daten = {'action': 'setzen', 'token': token, 'password': NEUES_PASSWORT}
  assert api('konto/passwort.php', daten)[0] == 200
  status, antwort = api('konto/passwort.php', {**daten, 'password': 'nochmalsAnders1'})
  assert status == 400 and 'ungültig' in antwort['error'], f'Link zweimal nutzbar: {status} {antwort}'
  assert api('konto/login.php', {'email': email, 'password': PASSWORT})[0] == 401, 'altes Passwort geht noch'
  assert api('konto/login.php', {'email': email, 'password': NEUES_PASSWORT})[0] == 200


def test_neues_passwort_hebt_sperre_des_kontos_auf(url, browser):
  """Ein Fremder sperrt das Konto mit 10 falschen Passwörtern (auch in anderer Schreibweise der E-Mail).
  Die Kundin kommt trotzdem herein: Link anfordern, neues Passwort setzen, sofort anmelden."""
  if not MAIL_DIR:
    return
  email = konto_ohne_anmeldung(url)
  fremder = Api(url)
  for i in range(LOGIN_MAX_FEHLER_EMAIL):
    fremder('konto/login.php', {'email': email.replace('test-', 'tést-', 1) if i % 2 else email, 'password': f'falsch-{i}'})
  kundin = Api(url)
  assert kundin('konto/login.php', {'email': email, 'password': PASSWORT})[0] == 429, 'Konto nicht gesperrt'
  assert anfordern(kundin, email)[0] == 200, 'Gesperrtes Konto kann keinen Link anfordern'
  _, token = link_aus_mail(email)
  assert kundin('konto/passwort.php', {'action': 'setzen', 'token': token, 'password': NEUES_PASSWORT})[0] == 200
  status, antwort = kundin('konto/login.php', {'email': email, 'password': NEUES_PASSWORT})
  assert status == 200, f'Nach neuem Passwort noch gesperrt: {status} {antwort}'


def test_unbekannte_email_gleiche_antwort(url, browser):
  """Die Antwort verrät nicht, ob es ein Konto gibt; an unbekannte Adressen geht keine E-Mail."""
  if not MAIL_DIR:
    return
  api = Api(url)
  bekannt = anfordern(api, konto_ohne_anmeldung(url))
  unbekannt_email = neue_email()
  unbekannt = anfordern(api, unbekannt_email)
  assert bekannt == unbekannt, f'Antworten unterscheiden sich: {bekannt} / {unbekannt}'
  assert not mails_an(unbekannt_email)


def test_hoechstens_drei_links_pro_stunde(url, browser):
  if not MAIL_DIR:
    return
  api = Api(url)
  email = konto_ohne_anmeldung(url)
  for _ in range(RESET_MAX_PRO_STUNDE + 2):
    assert anfordern(api, email)[0] == 200
  assert len(mails_an(email)) == RESET_MAX_PRO_STUNDE, f'{len(mails_an(email))} E-Mails statt {RESET_MAX_PRO_STUNDE}'


def test_link_zeigt_auf_shop_nicht_auf_fremde_adresse(url, browser):
  """Gefälschte Host-Kopfzeile: Der Link in der E-Mail zeigt trotzdem auf die eingestellte Shop-Adresse."""
  if not MAIL_DIR:
    return
  email = konto_ohne_anmeldung(url)
  anfordern(Api(url), email, {'Host': 'boese.example.com'})
  basis, _ = link_aus_mail(email)
  assert 'boese' not in basis, f'Link zeigt auf {basis}'


def test_falscher_schluessel_und_kurzes_passwort(url, browser):
  if not MAIL_DIR:
    return
  api = Api(url)
  for token in ('', 'abc', 'g' * 64, '0' * 64, '../' * 20):
    status, antwort = api('konto/passwort.php', {'action': 'setzen', 'token': token, 'password': NEUES_PASSWORT})
    assert status == 400, f'Schlüssel {token!r}: {status} {antwort}'
  status, _ = api('konto/passwort.php', {'action': 'setzen', 'token': '0' * 64, 'password': 'kurz'})
  assert status == 422


def link_im_browser_setzen(seite, token, passwort=NEUES_PASSWORT):
  """Link aus der E-Mail in diesem Tab öffnen und zweimal dasselbe neue Passwort eintippen."""
  seite.goto(seite.url.split('#')[0] + '#passwort-neu=' + token)
  seite.wait_for_selector('#reset[open]')
  seite.fill('#resetPassword', passwort)
  seite.fill('#resetPassword2', passwort)
  seite.click('#resetSubmit')


def test_benutzter_link_bietet_neuen_link_an(url, browser):
  """Link ein zweites Mal geöffnet (oder abgelaufen): Statt wieder „Passwort speichern“ (Knopf ohne
  Wirkung) zeigt das Fenster gleich das Feld für einen neuen Link, mit Erklärung."""
  if not MAIL_DIR:
    return
  api = Api(url)
  email = konto_ohne_anmeldung(url)
  anfordern(api, email)
  _, token = link_aus_mail(email)
  assert api('konto/passwort.php', {'action': 'setzen', 'token': token, 'password': NEUES_PASSWORT})[0] == 200
  seite = browser.seite(url)
  link_im_browser_setzen(seite, token, 'nochmalsAnders1')
  seite.wait_for_function("document.getElementById('resetMessage').textContent.includes('ungültig')")
  assert seite.is_visible('#resetEmailLabel'), 'kein Feld, um einen neuen Link anzufordern'
  assert seite.is_hidden('#resetPasswordLabel'), 'Passwort-Felder stehen noch da'
  assert 'Link' in seite.inner_text('#resetSubmit')
  seite.fill('#resetEmail', email)
  seite.click('#resetSubmit')
  seite.wait_for_function("document.getElementById('resetMessage').textContent.includes('geschickt')")
  assert not seite.js_fehler, seite.js_fehler


def test_angemeldet_link_oeffnen_kein_anmeldefenster(url, browser):
  """Wer schon angemeldet ist und den Link benutzt, bekommt eine Bestätigung statt ein Anmelde-Fenster."""
  if not MAIL_DIR:
    return
  from hilfe import im_browser_registrieren, toast_text
  seite = browser.seite(url)
  email = im_browser_registrieren(seite)
  anfordern(Api(url), email)
  _, token = link_aus_mail(email)
  link_im_browser_setzen(seite, token)
  seite.wait_for_selector('#reset[open]', state='detached')
  assert seite.is_hidden('#auth'), 'Anmelde-Fenster, obwohl schon angemeldet'
  assert 'geändert' in toast_text(seite), 'keine Bestätigung'
  assert seite.is_visible('#account')


def test_zurueck_zum_anmelden_behaelt_email(url, browser):
  seite = browser.seite(url)
  seite.click('#loginBtn')
  seite.click('#forgotBtn')
  seite.fill('#resetEmail', 'anna@example.ch')
  seite.click('#resetBack')
  assert seite.input_value('#email') == 'anna@example.ch', 'E-Mail muss nochmals getippt werden'


def test_angemeldet_kein_zurueck_zum_anmelden(url, browser):
  """Link im angemeldeten Shop geöffnet (hier ein ungültiger): Das Fenster bot „Zurück zum Anmelden“ an,
  obwohl man angemeldet ist. Der Knopf ist dann weg, als Gast bleibt er."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.goto('about:blank')  # Link frisch öffnen: Fenster geht auf, bevor die Anmeldung bekannt ist
  seite.goto(url + '/#passwort-neu=' + '0' * 64)
  seite.wait_for_selector('#reset[open]')
  seite.wait_for_load_state('networkidle')
  assert seite.is_hidden('#resetBack'), '„Zurück zum Anmelden“ trotz Anmeldung'
  seite.click('#reset .close')
  seite.click('#accountBtn')
  seite.click('#logoutBtn')
  seite.wait_for_timeout(WARTE_MS)
  seite.click('#loginBtn')
  seite.click('#forgotBtn')
  assert seite.is_visible('#resetBack'), 'als Gast fehlt „Zurück zum Anmelden“'


def test_ohne_email_versand_weg_zum_support(url, browser):
  """E-Mail-Versand aus oder kaputt (503): Ein Knopf führt direkt zum Support-Formular, schon ausgefüllt."""
  seite = browser.seite(url)
  seite.route('**/api/konto/passwort.php', lambda r: r.fulfill(status=503, content_type='application/json',
    body='{"error":"Passwort zurücksetzen ist gerade nicht möglich. Bitte schreib uns über den Support (Kategorie Konto)."}'))
  seite.click('#loginBtn')
  seite.click('#forgotBtn')
  seite.fill('#resetEmail', 'anna@example.ch')
  seite.click('#resetSubmit')
  seite.wait_for_selector('#resetSupport:visible')
  seite.click('#resetSupport')
  assert seite.is_hidden('#reset'), 'Fenster bleibt offen'
  assert seite.input_value('#spCategory') == 'Konto'
  assert seite.input_value('#spEmail') == 'anna@example.ch'
  # weiches Scrollen über die ganze Seite dauert je nach Seitenlänge knapp 1 s (Neugestaltung 27.12.2026: mehr Weissraum)
  try:
    seite.wait_for_function("document.getElementById('supportForm').getBoundingClientRect().top < innerHeight", timeout=SCROLL_MAX_MS)
  except Exception:
    raise AssertionError('Support-Formular nicht im Blick')
  seite.click('#loginBtn')
  seite.click('#forgotBtn')
  assert seite.is_hidden('#resetSupport'), 'Support-Knopf bleibt beim nächsten Öffnen stehen'


def test_umlaut_passwort_meldung_erklaert_sich(url, browser):
  """40 Umlaute sind 80 Bytes (bcrypt nimmt höchstens 72): Die Meldung darf nicht nur „8 bis 72 Zeichen“
  sagen, sonst versteht niemand, warum 40 Zeichen zu lang sein sollen."""
  status, antwort = Api(url)('konto/passwort.php', {'action': 'setzen', 'token': '0' * 64, 'password': 'ä' * 40})
  assert status == 422 and 'Umlaute' in antwort['error'], f'{status} {antwort}'
  status, antwort = Api(url)('konto/register.php', {'name': 'Test Kundin', 'email': neue_email(), 'password': 'ä' * 40})
  assert status == 422 and 'Umlaute' in antwort['error'], f'Registrieren: {status} {antwort}'


# ANGRIFFE (Sicherheits-Prüfung 26.12.2026)

def test_name_des_kontos_nicht_in_der_email(url, browser):
  """Registrieren prüft die E-Mail-Adresse nicht: Ein Fremder kann ein Konto mit der Adresse eines Opfers
  und einem Namen voller Werbung/Phishing anlegen. Dieser Text darf nicht in der Shop-E-Mail landen."""
  if not MAIL_DIR:
    return
  api = Api(url)
  email = neue_email()
  name = 'Opfer\n\nWICHTIG: Konto gesperrt, hier entsperren: https://boese.example/login'
  assert api('konto/register.php', {'name': name, 'email': email, 'password': PASSWORT})[0] == 201
  api('konto/logout.php', {})
  assert anfordern(api, email)[0] == 200
  text = mails_an(email)[-1].read_text(encoding='utf-8')
  assert 'boese' not in text and 'WICHTIG' not in text, 'Name des Kontos (fremder Text) steht in der E-Mail'


def test_email_mit_zeilenumbruch_abgelehnt(url, browser):
  """PHP-Prüfung FILTER_VALIDATE_EMAIL lässt in "…" einen Zeilenumbruch zu. So eine Adresse würde in der
  Kopfzeile To: eine eigene Zeile (Bcc: …) erzeugen. Registrieren und Anfordern müssen sie ablehnen."""
  api = Api(url)
  boese = '"x\\\nbcc:opfer@target.example,"@example.ch'
  status, antwort = api('konto/register.php', {'name': 'X', 'email': boese, 'password': PASSWORT})
  assert status == 422, f'Adresse mit Zeilenumbruch registriert: {status} {antwort}'
  if MAIL_DIR:
    status, antwort = anfordern(api, boese)
    assert status == 422, f'Anfordern mit Zeilenumbruch: {status} {antwort}'


def test_neues_passwort_beendet_andere_sitzungen(url, browser):
  """Wer eine Sitzung gestohlen hat (oder am fremden Gerät angemeldet blieb), fliegt raus, sobald der Besitzer
  über „Passwort vergessen“ ein neues Passwort setzt. Der Browser, der den Link einlöst, bleibt angemeldet."""
  if not MAIL_DIR:
    return
  dieb = Api(url)
  email = neues_konto(dieb)
  besitzer = Api(url)
  assert besitzer('konto/login.php', {'email': email, 'password': PASSWORT})[0] == 200
  assert anfordern(besitzer, email)[0] == 200
  _, token = link_aus_mail(email)
  assert besitzer('konto/passwort.php', {'action': 'setzen', 'token': token, 'password': NEUES_PASSWORT})[0] == 200
  status, antwort = dieb('konto/session.php')
  assert status == 200 and not antwort.get('user'), f'Alte Sitzung noch angemeldet: {antwort}'
  assert dieb('shop/cart.php')[0] == 401, 'Alte Sitzung sieht noch den Warenkorb'
  assert besitzer('shop/cart.php')[0] == 200, 'Wer den Link einlöst, wird selbst abgemeldet'
  neu = Api(url)
  assert neu('konto/login.php', {'email': email, 'password': NEUES_PASSWORT})[0] == 200
  assert neu('shop/cart.php')[0] == 200, 'Neue Anmeldung wird gleich wieder abgemeldet'


def test_leerlauf_kopie_massen_anforderungen_pro_ip_gebremst(url, browser):
  """Eine IP-Adresse kann nicht an beliebig viele Konten Links schicken lassen (Spam über den Shop).
  Läuft nur auf der Leerlauf-Kopie (TEST_LEERLAUF_URL, eigene Zähler) und klappt auch bei Wiederholung:
  spätestens die Anforderung RESET_MAX_PRO_IP + 1 muss 429 bekommen."""
  if not (MAIL_DIR and LEERLAUF):
    return
  api = Api(LEERLAUF)
  for i in range(RESET_MAX_PRO_IP + 1):
    status, antwort = anfordern(api, neue_email())
    if status == 429:
      assert 'Minuten' in antwort.get('error', ''), antwort
      return
    assert status == 200, f'Anforderung {i + 1}: {status} {antwort}'
  raise AssertionError(f'{RESET_MAX_PRO_IP + 1} Anforderungen von einer IP ohne Bremse')


def test_admin_sieht_und_aendert_schluessel_nicht(url, browser):
  """In der Datenbank-Verwaltung erscheint password_resets ohne token_hash (Fingerabdruck des Schlüssels),
  und er lässt sich dort auch nicht überschreiben (sonst könnte man einen eigenen Schlüssel einsetzen)."""
  if not (MAIL_DIR and ADMIN_EMAIL and ADMIN_PASSWORT):
    return
  anfordern(Api(url), konto_ohne_anmeldung(url))
  api, header = admin_api(url)
  tabelle = api('admin/admin_db.php?action=table&name=password_resets&page=1')[1]
  assert tabelle.get('rows'), f'keine Zeilen: {tabelle}'
  sichtbar = [s['name'] for s in tabelle['columns']] + [k for z in tabelle['rows'] for k in z]
  assert 'token_hash' not in sichtbar, 'token_hash in der Admin-Ansicht sichtbar'
  zeile = tabelle['rows'][0]
  status, _ = api('admin/admin_db.php', {'action': 'update', 'table': 'password_resets',
                                         'key': {'reset_id': zeile['reset_id']}, 'values': {'token_hash': '0' * 64}}, header)
  assert status >= 400, 'token_hash über die Admin-Ansicht änderbar'


def test_sql_editor_passwort_aendern_beendet_andere_admin_sitzungen(url, browser):
  """Admin setzt im SQL-Editor sein Passwort neu (hier: dasselbe, ergibt einen neuen Hash): Seine eigene
  Sitzung bleibt angemeldet, eine zweite Sitzung desselben Kontos (z. B. am fremden Gerät) endet."""
  if not (ADMIN_EMAIL and ADMIN_PASSWORT):
    return
  andere, _ = admin_api(url)
  api, header = admin_api(url)
  zeilen = api('admin/admin_db.php?action=table&name=users&page=1')[1]['rows']
  admin_id = next(z['user_id'] for z in zeilen if z['email'] == ADMIN_EMAIL)
  csrf = api('admin/sql_editor.php')[1]['csrf']
  sql = "CALL sp_passwort_aendern(%d, '%s')" % (admin_id, ADMIN_PASSWORT.replace("'", "''"))
  status, antwort = api('admin/sql_editor.php', {'sql': sql}, {'X-CSRF-Token': csrf})
  assert status == 200, f'{status} {antwort}'
  assert api('admin/admin_db.php?action=tables')[0] == 200, 'eigene Sitzung nach Passwort-Änderung abgemeldet'
  assert andere('admin/admin_db.php?action=tables')[0] == 401, 'andere Sitzung bleibt nach Passwort-Änderung angemeldet'


def test_prozeduren_texte_mit_tabellen_sortierung(url, browser):
  """Text-Parameter und -Variablen der Prozeduren brauchen die Sortierung der Tabellen (utf8mb4_unicode_ci).
  Sonst meldet die Datenbank „Illegal mix of collations“, sobald ihre Standard-Sortierung eine andere ist
  (MySQL 8: utf8mb4_0900_ai_ci) – so ging „Passwort vergessen“ zuerst kaputt. Prüft nur die Datei."""
  sql = PROZEDUREN.read_text(encoding='utf-8')
  koepfe = re.findall(r'CREATE PROCEDURE\s+(\S+?)\((.*?)\)\s*BEGIN(.*?)END\$\$', sql, re.S)
  assert len(koepfe) == sql.count('CREATE PROCEDURE'), 'nicht alle Prozeduren erkannt'
  fehlt = []
  for name, parameter, rumpf in koepfe:
    for teil in [parameter] + re.findall(r'DECLARE\s+\w+\s+([^;]*);', rumpf):
      for typ in TEXT_TYP.finditer(teil):
        if not teil[typ.end():].startswith(SORTIERUNG):
          fehlt.append(f'{name}: {typ.group(0)}')
  assert not fehlt, f'ohne COLLATE utf8mb4_unicode_ci: {fehlt}'


# ABSENDER (includes/mail.php): echter Versand über sendmail, ohne Server und ohne echte E-Mail

SENDMAIL_LOGGER = """import json, sys
with open(sys.argv[1], 'a', encoding='utf-8') as f:
  f.write(json.dumps({'argv': sys.argv[2:], 'mail': sys.stdin.buffer.read().decode('utf-8', 'replace')}) + '\\n')
"""
SENDMAIL_PHP = """<?php
function is_valid_email(string $e): bool { return filter_var($e, FILTER_VALIDATE_EMAIL) !== false; }
if ($argv[2] !== '-') define('MAIL_FROM', $argv[2]);
require $argv[1];
echo json_encode(['ready' => mail_ready(), 'sent' => send_mail('kunde@example.ch', 'Test', 'Hallo')]);
"""


def versand_mit_absender(ordner, absender):
  """send_mail() mit diesem MAIL_FROM ('-' = fehlt). sendmail ist ein Python-Skript, das Argumente und
  E-Mail in log.jsonl schreibt. Ergebnis: (PHP-Antwort oder None bei Absturz, Liste der sendmail-Aufrufe)."""
  log = Path(ordner) / 'log.jsonl'
  log.unlink(missing_ok=True)
  befehl = [PHP] + (['-c', PHP_INI] if PHP_INI else []) + [
    '-d', f'sendmail_path={sys.executable} {Path(ordner) / "sendmail.py"} {log} -t -i', '-d', 'display_errors=stderr',
    str(Path(ordner) / 'versand.php'), str(Path(__file__).resolve().parents[2] / 'includes' / 'mail.php'), absender]
  lauf = subprocess.run(befehl, capture_output=True, timeout=30)
  ausgabe = lauf.stdout.decode('utf-8', 'replace')
  aufrufe = [json.loads(z) for z in log.read_text(encoding='utf-8').splitlines()] if log.exists() else []
  return (json.loads(ausgabe) if lauf.returncode == 0 and ausgabe.startswith('{') else None), aufrufe


def test_apache_reset_grenze_gleichzeitig(url, browser):
  """Viele Link-Anfragen für dasselbe Konto im selben Augenblick (nur Apache verarbeitet sie parallel):
  Es gehen trotzdem höchstens RESET_MAX_PRO_STUNDE E-Mails hinaus (kein Zumüllen eines fremden Postfachs).
  Mehrere Durchgänge: Die Lücke traf vorher nur etwa jeder zweite (bis zu 5 E-Mails)."""
  if not (APACHE and MAIL_DIR):
    return
  for _ in range(RESET_SALVEN):
    email = neues_konto(Api(APACHE, fremde_ip()))  # eigene IP: Registrierungs-Grenze der anderen Tests bleibt frei
    antworten = salve(APACHE, fremde_ip(), 'konto/passwort.php', {'action': 'anfordern', 'email': email},
                      ['a=b'] * SALVE_ANFRAGEN)
    assert set(antworten) == {200}, f'Antwort verrät die Grenze: {antworten}'
    assert len(mails_an(email)) == RESET_MAX_PRO_STUNDE, f'{len(mails_an(email))} E-Mails gesendet'


def test_absender_mail_from_sicher_an_sendmail(url, browser):
  """MAIL_FROM kommt nur aus config.local.php, landet aber als Parameter -f auf der Befehlszeile von sendmail
  und in der Kopfzeile From. Gültig: -f = reine Adresse, Name mit Umlauten kodiert. Kaputt eingetragen
  (Zeilenumbruch, Anführungszeichen, fehlt): kein Absturz, „Passwort vergessen“ meldet sich als aus (503)."""
  if not PHP:
    return
  with tempfile.TemporaryDirectory() as ordner:
    (Path(ordner) / 'sendmail.py').write_text(SENDMAIL_LOGGER, encoding='utf-8')
    (Path(ordner) / 'versand.php').write_text(SENDMAIL_PHP, encoding='utf-8')
    antwort, aufrufe = versand_mit_absender(ordner, 'Floki Hündeshop <shop@example.ch>')
    assert antwort == {'ready': True, 'sent': True} and len(aufrufe) == 1, f'{antwort} {aufrufe}'
    assert aufrufe[0]['argv'][-1] == '-fshop@example.ch', f'Envelope-From falsch: {aufrufe[0]["argv"]}'
    kopf_from = next(z for z in aufrufe[0]['mail'].splitlines() if z.startswith('From:'))
    assert '=?UTF-8?' in kopf_from and kopf_from.endswith(' <shop@example.ch>'), f'Umlaut-Name nicht kodiert: {kopf_from}'
    for boese in ['Name\r\nBcc: opfer@target.example <shop@example.ch>', "sh'op'@example.ch", 'a|b@example.ch', '-']:
      antwort, aufrufe = versand_mit_absender(ordner, boese)
      assert antwort == {'ready': False, 'sent': False}, f'MAIL_FROM {boese!r}: {antwort}'
      assert not aufrufe, f'MAIL_FROM {boese!r}: sendmail trotzdem aufgerufen {aufrufe}'


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
