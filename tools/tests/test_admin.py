"""Funktions-Tests für den Admin-Bereich (admin.html). Brauchen ein Admin-Konto der Test-DB
(Umgebungsvariablen TEST_ADMIN_EMAIL / TEST_ADMIN_PASSWORT, siehe run.py)."""
import os
from hilfe import Api, WARTE_MS, anfragen_verzoegern

ADMIN_EMAIL = os.environ.get('TEST_ADMIN_EMAIL', '')
ADMIN_PASSWORT = os.environ.get('TEST_ADMIN_PASSWORT', '')
TESTFRAGE = 'Funktionstest Doppelklick'


def admin_anmelden(seite):
  """Anmelde-Formular in admin.html ausfüllen und warten, bis die Verwaltung da ist."""
  seite.fill('#loginEmail', ADMIN_EMAIL)
  seite.fill('#loginPassword', ADMIN_PASSWORT)
  seite.press('#loginPassword', 'Enter')
  seite.wait_for_selector('#adminMain:not([hidden])')


def admin_seite(url, browser):
  seite = browser.seite(url + '/admin.html')
  admin_anmelden(seite)
  return seite


def admin_api(url):
  api = Api(url)
  status, antwort = api('admin/admin_login.php', {'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORT})
  assert status == 200, f'Admin-Login fehlgeschlagen: {status} {antwort}'
  csrf = api('admin/admin_db.php?action=tables')[1]['csrf']
  return api, {'X-CSRF-Token': csrf}


def testfragen_loeschen(url):
  """Aufräumen: die vom Test angelegten FAQ-Zeilen wieder entfernen."""
  api, header = admin_api(url)
  for zeile in api('admin/admin_db.php?action=table&name=faq&page=1')[1]['rows']:
    if zeile['question'] == TESTFRAGE:
      api('admin/admin_db.php', {'action': 'delete', 'table': 'faq', 'key': {'faq_id': zeile['faq_id']}}, header)


def anzahl_testfragen(url):
  api, _ = admin_api(url)
  return sum(z['question'] == TESTFRAGE for z in api('admin/admin_db.php?action=table&name=faq&page=1')[1]['rows'])


# ---------------------------------------------------------------------------

def test_admin_zeile_doppelklick_einmal(url, browser):
  """Doppelklick auf 'Speichern' bei einer neuen Zeile fügt sie nur einmal ein."""
  testfragen_loeschen(url)
  seite = admin_seite(url, browser)
  seite.click('#tableList button[data-table="faq"]')
  seite.wait_for_timeout(WARTE_MS)
  seite.evaluate('openRow(null)')
  seite.fill('#rowFields [name=question]', TESTFRAGE)
  seite.fill('#rowFields [name=answer]', 'Test')
  seite.fill('#rowFields [name=visible]', '0')  # Website-Besucher sehen die Testfrage nicht
  anfragen_verzoegern(seite, 'admin_db.php', 400)
  seite.locator('#rowForm button[type=submit]').dblclick()
  seite.wait_for_timeout(3 * WARTE_MS)
  anzahl = anzahl_testfragen(url)
  testfragen_loeschen(url)
  assert anzahl == 1, f'Zeile {anzahl}-mal eingefügt'


def test_admin_antwort_doppelklick_einmal(url, browser):
  """Doppelklick auf 'Antwort senden' im Support speichert die Antwort nur einmal."""
  kunde = Api(url)
  status, antwort = kunde('support/tickets.php', {
    'action': 'create', 'name': 'Test', 'email': 'support-test@example.ch', 'category': 'Sonstiges',
    'subject': 'Doppelklick-Test', 'message': 'Hallo', 'website': ''})
  if status == 429:
    raise AssertionError('Support-Limit (5 pro Stunde) erreicht: Test-DB neu aufsetzen oder 1 Stunde warten')
  assert status == 201, antwort
  ticket = antwort['ticket_id']
  seite = admin_seite(url, browser)
  seite.click('#supportOpen')
  seite.click(f'#supportTable tr[data-ticket="{ticket}"]')
  seite.wait_for_timeout(WARTE_MS)
  seite.fill('#supportReply', 'Antwort aus dem Test')
  anfragen_verzoegern(seite, 'support.php', 400)
  seite.locator('#supportReplyForm button[type=submit]').dblclick()
  seite.wait_for_timeout(3 * WARTE_MS)
  api, header = admin_api(url)
  nachrichten = len(api(f'admin/support.php?ticket_id={ticket}')[1]['messages'])
  api('admin/support.php', {'action': 'delete', 'ticket_id': ticket}, header)
  assert nachrichten == 2, f'{nachrichten} Nachrichten statt 2 (Kunde + eine Antwort)'


def test_admin_login_ohne_server_deutsch(url, browser):
  """Admin-Login, wenn der Server nicht antwortet: verständliche deutsche Meldung."""
  seite = browser.seite(url + '/admin.html')
  seite.route('**/api/admin/admin_login.php', lambda r: r.abort())
  seite.fill('#loginEmail', 'admin@example.ch')
  seite.fill('#loginPassword', 'irgendwas1')
  seite.press('#loginPassword', 'Enter')
  seite.wait_for_timeout(WARTE_MS)
  text = seite.text_content('#loginMessage')
  assert 'Server nicht erreichbar' in text, f'Meldung: {text!r}'


def test_admin_datenbank_weg_bleibt_meldung(url, browser):
  """Datenbank weg beim Öffnen des Admin-Bereichs: Meldung bleibt stehen, statt leerer Seite."""
  seite = browser.seite(url + '/admin.html', warten=False)
  seite.route('**/api/admin/admin_db.php*', lambda r: r.fulfill(
    status=500, content_type='application/json', body='{"error":"Serverfehler. Bitte später erneut versuchen."}'))
  seite.reload()
  seite.wait_for_timeout(5 * WARTE_MS)  # länger als der Toast stehen bleibt
  assert seite.is_visible('#loginMessage') and 'Serverfehler' in seite.text_content('#loginMessage'), \
    'Admin-Bereich bleibt leer, keine Meldung sichtbar'


def test_admin_antwort_auf_geloeschte_anfrage(url, browser):
  """Anfrage offen, ein anderer Admin hat sie gelöscht: Antwort senden → Meldung, Anfrage zu, Liste neu."""
  seite = admin_seite(url, browser)
  seite.click('#supportOpen')
  seite.wait_for_timeout(WARTE_MS)
  seite.evaluate("ticketId = 999999; $('supportDetail').hidden = false")  # so offen, wie vor dem Löschen
  seite.fill('#supportReply', 'Antwort')
  seite.click('#supportReplyForm button[type=submit]')
  seite.wait_for_timeout(WARTE_MS)
  assert 'gibt es nicht' in seite.text_content('#toast'), seite.text_content('#toast')
  assert seite.is_hidden('#supportDetail'), 'gelöschte Anfrage bleibt offen, jede Antwort scheitert wieder'


def test_admin_abgelaufen_sagt_warum_und_behaelt_eingabe(url, browser):
  """Admin tippt im SQL-Editor, die Anmeldung läuft ab (Leerlauf): Früher stand nur 2 Sekunden
  'Admin-Login erforderlich.' da und dann ein leeres Login-Formular. Jetzt bleibt eine Erklärung stehen,
  und nach dem Anmelden steht der Befehl noch im Editor."""
  seite = admin_seite(url, browser)
  seite.click('#sqlOpen')
  seite.wait_for_timeout(WARTE_MS)
  seite.fill('#sqlInput', 'CALL sp_faq_liste()')
  seite.context.clear_cookies()
  seite.click('#sqlRun')
  seite.wait_for_selector('#denied:not([hidden])')
  seite.wait_for_timeout(3000)  # länger als die kurze Meldung oben
  assert 'abgelaufen' in seite.text_content('#loginMessage'), f'Login sagt nicht warum: {seite.text_content("#loginMessage")!r}'
  seite.fill('#loginEmail', ADMIN_EMAIL)
  seite.fill('#loginPassword', ADMIN_PASSWORT)
  seite.press('#loginPassword', 'Enter')
  seite.wait_for_selector('#adminMain:not([hidden])')
  assert seite.input_value('#sqlInput') == 'CALL sp_faq_liste()', 'Befehl im SQL-Editor ist weg'


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
