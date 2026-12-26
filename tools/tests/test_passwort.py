"""Tests „Passwort vergessen“ (api/konto/passwort.php): Link anfordern, E-Mail lesen, neues Passwort setzen.
Die Testserver schreiben E-Mails als Datei statt sie zu senden: in ihrer config.local.php steht
const MAIL_TEST_DIR = '<ordner>'; denselben Ordner bekommen die Tests über TEST_MAIL_DIR.
Ohne TEST_MAIL_DIR werden diese Tests übersprungen."""
import os, re
from pathlib import Path
from hilfe import Api, PASSWORT, neue_email, neues_konto

MAIL_DIR = os.environ.get('TEST_MAIL_DIR', '')
NEUES_PASSWORT = 'neuesPasswort9'
RESET_MAX_PRO_STUNDE = 3            # gleich wie in api/konto/passwort.php
LINK = re.compile(r'(https?://\S+)/#passwort-neu=([a-f0-9]{64})')
TEXT_TYP = re.compile(r'\b(?:VAR)?CHAR\(\d+\)|\bTEXT\b')
SORTIERUNG = ' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci'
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
  seite.wait_for_timeout(600)
  assert seite.evaluate("document.getElementById('supportForm').getBoundingClientRect().top < innerHeight"), \
    'Support-Formular nicht im Blick'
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


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
