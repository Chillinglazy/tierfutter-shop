"""Datenschutz-Tests (brauchen das Test-Admin-Konto): alte IP-Adressen werden automatisch entfernt.
Fristen wie in includes/config.php: Login-Protokoll nach 6 Monaten löschen, Support-IP nach 1 Tag leeren.
Die alten Zeilen legt der Test über die Admin-Datenbankverwaltung an (Datum weit in der Vergangenheit)."""
from hilfe import Api, fremde_ip, neues_konto
from test_admin import ADMIN_EMAIL, admin_api

ALTES_DATUM = '2020-01-01 10:00:00'   # weit älter als jede Frist
ALTE_LOGIN_IP = '203.0.113.7'         # Adressen aus dem Dokumentations-Bereich (gehören niemandem)
ALTE_TICKET_IP = '203.0.113.8'
NEUE_TICKET_IP = '203.0.113.9'
BETREFF = 'Test Datenschutz-Frist'


def alle_zeilen(api, tabelle):
  """Alle Zeilen einer Tabelle über alle Seiten der Admin-Ansicht."""
  zeilen, seite, seiten = [], 1, 1
  while seite <= seiten:
    antwort = api(f'admin/admin_db.php?action=table&name={tabelle}&page={seite}')[1]
    zeilen += antwort['rows']
    seiten = antwort['pages']
    seite += 1
  return zeilen


def zeile_anlegen(api, header, tabelle, werte):
  status, antwort = api('admin/admin_db.php', {'action': 'insert', 'table': tabelle, 'values': werte}, header)
  assert status == 201, (tabelle, status, antwort)


def testanfragen(api):
  return [t for t in alle_zeilen(api, 'support_tickets') if t['subject'] == BETREFF]


def test_support_ip_nur_bei_gaesten(url, browser):
  """Die IP dient nur der Spam-Grenze für Gäste: Bei Angemeldeten (Grenze pro Konto) wird keine gespeichert."""
  if not ADMIN_EMAIL:
    return
  api, header = admin_api(url)
  ip = fremde_ip()
  kunde, gast = Api(url, ip), Api(url, ip)
  neues_konto(kunde)
  anfrage = {'action': 'create', 'category': 'Sonstiges', 'subject': BETREFF, 'message': 'Test', 'website': ''}
  try:
    assert kunde('support/tickets.php', {**anfrage, 'account': True})[0] == 201
    assert gast('support/tickets.php', {**anfrage, 'name': 'Gast', 'email': 'gast@example.ch'})[0] == 201
    ips = {t['user_id'] is None: t['ip_address'] for t in testanfragen(api)}
    assert ips == {False: None, True: ip}, f'gespeicherte IPs (Gast ja/nein): {ips}'
  finally:
    testanfragen_loeschen(api, header)


def testanfragen_loeschen(api, header):
  for t in testanfragen(api):
    api('admin/admin_db.php', {'action': 'delete', 'table': 'support_tickets', 'key': {'ticket_id': t['ticket_id']}}, header)


def test_alte_ip_adressen_werden_entfernt(url, browser):
  """Nach einem Login: Login-Eintrag älter als 6 Monate ist weg, Support-IP älter als 1 Tag ist leer,
  eine frische Support-IP bleibt (Spam-Grenze braucht sie)."""
  api, header = admin_api(url)
  testanfragen_loeschen(api, header)
  admin_id = next(u['user_id'] for u in alle_zeilen(api, 'users') if u['email'] == ADMIN_EMAIL)
  zeile_anlegen(api, header, 'login_log', {'user_id': admin_id, 'login_at': ALTES_DATUM, 'ip_address': ALTE_LOGIN_IP})
  anfrage = {'name': 'Test', 'email': 'frist@example.ch', 'category': 'Sonstiges', 'subject': BETREFF}
  zeile_anlegen(api, header, 'support_tickets', {**anfrage, 'ip_address': ALTE_TICKET_IP, 'created_at': ALTES_DATUM})
  zeile_anlegen(api, header, 'support_tickets', {**anfrage, 'ip_address': NEUE_TICKET_IP})
  try:
    neues_konto(type(api)(url))  # ein beliebiger Login startet das Aufräumen
    assert not [z for z in alle_zeilen(api, 'login_log') if z['ip_address'] == ALTE_LOGIN_IP], 'alter Login-Eintrag noch da'
    ips = {t['ip_address'] for t in testanfragen(api)}
    assert ALTE_TICKET_IP not in ips, f'alte Support-IP nicht geleert: {ips}'
    assert NEUE_TICKET_IP in ips, f'frische Support-IP fehlt: {ips}'
    assert len(testanfragen(api)) == 2, 'Anfragen selbst müssen bleiben'
  finally:
    testanfragen_loeschen(api, header)


def test_fristen_greifen_auch_ohne_login(url, browser):
  """Wochenlang nur Gäste (kein Login, keine neue Anfrage): Ein Besuch der Seite (konto/session.php)
  räumt trotzdem auf. Vorher geschah das nur beim Login und beim Support."""
  api, header = admin_api(url)  # Login vor dem Anlegen, damit nur der Gast-Besuch aufräumen kann
  testanfragen_loeschen(api, header)
  admin_id = next(u['user_id'] for u in alle_zeilen(api, 'users') if u['email'] == ADMIN_EMAIL)
  zeile_anlegen(api, header, 'login_log', {'user_id': admin_id, 'login_at': ALTES_DATUM, 'ip_address': ALTE_LOGIN_IP})
  anfrage = {'name': 'Test', 'email': 'frist@example.ch', 'category': 'Sonstiges', 'subject': BETREFF}
  zeile_anlegen(api, header, 'support_tickets', {**anfrage, 'ip_address': ALTE_TICKET_IP, 'created_at': ALTES_DATUM})
  try:
    assert type(api)(url)('konto/session.php')[1].get('user') is None  # neuer Gast öffnet die Seite
    assert not [z for z in alle_zeilen(api, 'login_log') if z['ip_address'] == ALTE_LOGIN_IP], 'alter Login-Eintrag noch da'
    assert ALTE_TICKET_IP not in {t['ip_address'] for t in testanfragen(api)}, 'alte Support-IP nicht geleert'
  finally:
    testanfragen_loeschen(api, header)


def test_admin_support_liste_leert_alte_ip(url, browser):
  """Auch die Admin-Liste der Support-Anfragen räumt auf: alte Support-IP leer, frische bleibt."""
  api, header = admin_api(url)
  testanfragen_loeschen(api, header)
  anfrage = {'name': 'Test', 'email': 'frist@example.ch', 'category': 'Sonstiges', 'subject': BETREFF}
  zeile_anlegen(api, header, 'support_tickets', {**anfrage, 'ip_address': ALTE_TICKET_IP, 'created_at': ALTES_DATUM})
  zeile_anlegen(api, header, 'support_tickets', {**anfrage, 'ip_address': NEUE_TICKET_IP})
  try:
    assert api('admin/support.php')[0] == 200
    ips = {t['ip_address'] for t in testanfragen(api)}
    assert ips == {None, NEUE_TICKET_IP}, f'Support-IPs nach Admin-Liste: {ips}'
  finally:
    testanfragen_loeschen(api, header)


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
