"""Sicherheits-Tests: greifen den Shop an wie ein Fremder (Passwort raten, Session unterschieben,
riesige Anfragen, Wartung umgehen) und prüfen, dass der Server sich wehrt.
Reine HTTP-Tests (urllib), laufen über run.py wie die anderen Tests.

Die Tests mit Apache (Sperren aus .htaccess, Sicherheits-Kopfzeilen, Wartungs-Vorschau) laufen nur,
wenn TEST_APACHE_URL gesetzt ist (php -S liest keine .htaccess), z. B. TEST_APACHE_URL=http://127.0.0.1:8153.
Die Apache-Kopie muss dieselbe Test-DB nutzen wie der erste --url-Server.
Hinweis: Ein Lauf zählt pro Testserver 31 falsche Passwörter für die IP 127.0.0.1 (dazu auf Apache bis zu 40
gleichzeitige). Die Sperre pro IP greift bei 100 in 15 Minuten (LOGIN_MAX_FEHLER_IP): nach etwa 3 Läufen in
15 Minuten kurz warten oder die Zähler-Ordner tierfutter-anmeldung-* im Temp-Ordner der Testkopien löschen.
"""
import json, os, secrets, socket, subprocess, tempfile, time, urllib.error, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hilfe import (Api, PASSWORT, PHP, PHP_INI, WARTE_MS, fremde_ip, im_browser_registrieren, neue_email, neues_konto,
                   registrieren)
from test_admin import ADMIN_EMAIL, ADMIN_PASSWORT, admin_anmelden, admin_api, admin_seite
from test_datenschutz import zeile_anlegen

LOGIN_MAX_FEHLER_EMAIL = 10      # gleich wie in includes/anmelde_bremse.php (pro Konto)
LOGIN_MAX_FEHLER_IP = 100        # gleich wie in includes/anmelde_bremse.php
GLEICHZEITIG = 40                # so viele Rateversuche schickt der Test auf einmal
MAX_JSON_BYTES = 256 * 1024      # gleich wie in includes/config.php
MAX_CART_LINES = 100             # gleich wie in includes/config.php
REGISTRIERUNG_MAX_PRO_IP = 50    # gleich wie in api/konto/register.php (15 Minuten)
SUPPORT_MAX_PER_HOUR = 5         # gleich wie in includes/support.php
SUPPORT_MAX_PRO_ANSCHLUSS = 50   # gleich wie in includes/support.php (15 Minuten)
SUPPORT_MAX_MESSAGES = 50        # gleich wie in includes/support.php (pro Anfrage)
SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS = 200  # gleich wie in includes/support.php (15 Minuten)
SUPPORT_LISTE_MAX_NACHRICHTEN = 1000  # gleich wie in includes/support.php und sp_support_meine
SALVE_ANFRAGEN = 15              # gleichzeitige Support-Anfragen im Test
SALVE_WARTEN_S = 3               # so lange brauchen die PHP-Prozesse, bis alle auf das letzte Byte warten
APACHE = os.environ.get('TEST_APACHE_URL', '').rstrip('/')
# Testserver mit kurzer Leerlauf-Grenze: in seiner config.local.php steht
# define('SESSION_IDLE_SECONDS', 3); (echt: 30 Minuten). Ohne TEST_LEERLAUF_URL werden diese Tests übersprungen.
LEERLAUF = os.environ.get('TEST_LEERLAUF_URL', '').rstrip('/')
LEERLAUF_S = 3


def roh(url, daten=None, header=None, methode=None):
  """Anfrage ohne Cookie-Speicher: (Status, Kopfzeilen, Text)."""
  req = urllib.request.Request(url, data=daten, headers=header or {}, method=methode)
  try:
    antwort = urllib.request.urlopen(req, timeout=30)
    return antwort.status, antwort.headers, antwort.read()
  except urllib.error.HTTPError as e:
    return e.code, e.headers, e.read()


def test_passwort_raten_wird_gebremst(url, browser):
  """10 falsche Passwörter für ein Konto → auch das richtige Passwort wird 15 Minuten abgelehnt (429),
  im Shop-Login und im Admin-Login."""
  api = Api(url)
  email = neues_konto(api)
  api('konto/logout.php', {})
  fremder = Api(url)
  for i in range(LOGIN_MAX_FEHLER_EMAIL):
    pfad = 'konto/login.php' if i % 2 else 'admin/admin_login.php'
    status, antwort = fremder(pfad, {'email': email, 'password': f'falsch-{i}'})
    assert status == 401, f'Fehlversuch {i + 1}: {status} {antwort}'
  status, antwort = fremder('konto/login.php', {'email': email, 'password': PASSWORT})
  assert status == 429, f'Nach {LOGIN_MAX_FEHLER_EMAIL} Fehlversuchen kein Schutz: {status} {antwort}'
  assert 'Minuten' in antwort.get('error', ''), f'Meldung ohne Wartezeit: {antwort}'
  status, antwort = fremder('admin/admin_login.php', {'email': email, 'password': PASSWORT})
  assert status == 429, f'Admin-Login nicht gesperrt: {status} {antwort}'
  # Ein anderes Konto ist nicht betroffen
  status, antwort = Api(url)('konto/register.php', {'name': 'Test', 'email': neue_email(), 'password': PASSWORT})
  assert status == 201, f'Andere Kunden werden mitgesperrt: {status} {antwort}'


def test_richtiges_passwort_setzt_zaehler_zurueck(url, browser):
  """Wer sich ein paar Mal vertippt und dann richtig anmeldet, startet wieder bei 0 Fehlversuchen."""
  api = Api(url)
  email = neues_konto(api)
  api('konto/logout.php', {})
  for i in range(LOGIN_MAX_FEHLER_EMAIL - 1):
    status, _ = api('konto/login.php', {'email': email, 'password': 'vertippt'})
    assert status == 401, f'Versuch {i + 1}: {status}'
  status, antwort = api('konto/login.php', {'email': email, 'password': PASSWORT})
  assert status == 200, f'Richtiges Passwort abgelehnt: {status} {antwort}'
  api('konto/logout.php', {})
  for _ in range(2):  # ohne Zurücksetzen wären es jetzt 11 Fehlversuche → gesperrt
    api('konto/login.php', {'email': email, 'password': 'vertippt'})
  status, antwort = api('konto/login.php', {'email': email, 'password': PASSWORT})
  assert status == 200, f'Zähler nach erfolgreicher Anmeldung nicht zurückgesetzt: {status} {antwort}'


def test_andere_schreibweise_der_email_umgeht_bremse_nicht(url, browser):
  """Die Datenbank findet ein Konto auch mit Akzenten (öpfer@ = opfer@, Vergleich ohne Akzente). Darum zählt
  die Bremse pro Konto, nicht pro eingetippter Schreibweise: Nach 10 Fehlversuchen hilft „öpfer@…“ nicht weiter."""
  api = Api(url)
  email = neues_konto(api)
  api('konto/logout.php', {})
  fremder = Api(url)
  for i in range(LOGIN_MAX_FEHLER_EMAIL):
    fremder('konto/login.php', {'email': email, 'password': f'falsch-{i}'})
  for variante in (email.replace('test-', 'tést-', 1), email.replace('example', 'exämple'), email.upper()):
    for pfad in ('konto/login.php', 'admin/admin_login.php'):
      status, antwort = fremder(pfad, {'email': variante, 'password': PASSWORT})
      assert status == 429, f'{pfad} mit {variante!r} umgeht die Sperre: {status} {antwort}'


def test_ueberlange_email_beim_login_kein_serverfehler(url, browser):
  """Eine E-Mail mit Tausenden Zeichen ist einfach falsch (401), kein Serverfehler (500)."""
  for pfad in ('konto/login.php', 'admin/admin_login.php'):
    status, antwort = Api(url)(pfad, {'email': 'a' * 5000 + '@example.ch', 'password': 'falsch-123'})
    assert status == 401, f'{pfad}: {status} {antwort}'


def test_erfolgreiche_anmeldungen_zaehlen_nicht_fuer_ip(url, browser):
  """Viele richtige Anmeldungen von einer IP (Schulklasse hinter einem Router) sperren niemanden:
  Die Bremse zählt einen Versuch vorab und nimmt ihn beim richtigen Passwort wieder zurück."""
  api = Api(url)
  email = neues_konto(api)
  for i in range(LOGIN_MAX_FEHLER_IP + 1):
    status, antwort = api('konto/login.php', {'email': email, 'password': PASSWORT})
    assert status == 200, f'Anmeldung {i + 1} abgelehnt: {status} {antwort}'


def test_apache_gleichzeitige_fehlversuche_alle_gezaehlt(url, browser):
  """Viele falsche Passwörter GLEICHZEITIG (Apache verarbeitet sie parallel, php -S nacheinander):
  Höchstens 10 dürfen geprüft werden, der Rest bekommt 429. Vorher kamen von 40 etwa 29 durch."""
  if not APACHE:
    return
  email = neues_konto(Api(APACHE))

  def versuch(i):
    daten = json.dumps({'email': email, 'password': f'falsch-{i}'}).encode()
    return roh(APACHE + '/api/konto/login.php', daten, {'Content-Type': 'application/json'})[0]

  with ThreadPoolExecutor(GLEICHZEITIG) as pool:
    antworten = list(pool.map(versuch, range(GLEICHZEITIG)))
  geprueft = antworten.count(401)
  assert geprueft <= LOGIN_MAX_FEHLER_EMAIL, f'{geprueft} gleichzeitige Rateversuche geprüft: {antworten}'
  assert set(antworten) <= {401, 429}, f'Unerwartete Antworten: {antworten}'


def test_untergeschobene_session_id_wird_ersetzt(url, browser):
  """Session-Fixation: Eine vom Angreifer ausgedachte Session-ID darf der Server nicht übernehmen."""
  erfunden = 'angreifer' + secrets.token_hex(12)  # jedes Mal neu: alte Session-Dateien zählen nicht
  status, kopf, _ = roh(url + '/api/konto/session.php', header={'Cookie': 'PHPSESSID=' + erfunden})
  cookie = kopf.get('Set-Cookie') or ''
  assert status == 200
  assert cookie.startswith('PHPSESSID=') and erfunden not in cookie, \
    f'Server übernimmt fremde Session-ID (Set-Cookie: {cookie!r})'
  assert 'httponly' in cookie.lower() and 'samesite=strict' in cookie.lower(), f'Cookie-Schutz fehlt: {cookie}'


def test_riesige_anfrage_abgelehnt(url, browser):
  """Eine Anfrage über 256 KB wird nicht gelesen (413) – sonst kann man den Server mit Müll beschäftigen."""
  daten = json.dumps({'email': 'a@example.ch', 'password': 'x' * (MAX_JSON_BYTES + 10)}).encode()
  status, _, text = roh(url + '/api/konto/login.php', daten, {'Content-Type': 'application/json'})
  assert status == 413, f'Riesige Anfrage angenommen: {status} {text[:120]}'


def test_zu_viele_warenkorb_zeilen_abgelehnt(url, browser):
  """Gast-Bestellung und Warenkorb-Übernahme mit Tausenden Zeilen → 422 statt Tausender Datenbank-Abfragen."""
  viele = {str(i): 1 for i in range(1, MAX_CART_LINES + 2)}
  bestellung = {
    'first_name': 'Test', 'last_name': 'Kundin', 'email': 'bestellung@example.ch', 'phone': '079 123 45 67',
    'street': 'Testweg 1', 'zip': '8225', 'city': 'Siblingen', 'payment_method': 'Rechnung',
    'terms': True, 'privacy': True, 'items': viele}
  status, antwort = Api(url)('shop/order.php', bestellung)
  assert status == 422, f'Gast-Bestellung mit {len(viele)} Zeilen: {status} {antwort}'
  api = Api(url)
  neues_konto(api)
  status, antwort = api('shop/cart.php', {'action': 'merge', 'items': viele})
  assert status == 422, f'Warenkorb übernehmen mit {len(viele)} Zeilen: {status} {antwort}'
  status, antwort = api('shop/cart.php', {'action': 'merge', 'items': {'1': 2}})
  assert status == 200 and antwort['items'] == {'1': 2}, f'Normale Übernahme geht nicht mehr: {status} {antwort}'


def test_api_antwort_nicht_als_html(url, browser):
  """API-Antworten tragen X-Content-Type-Options: nosniff (JSON wird nie als Seite/Skript gedeutet)."""
  _, kopf, _ = roh(url + '/api/shop/products.php')
  assert kopf.get('X-Content-Type-Options') == 'nosniff', f'nosniff fehlt: {dict(kopf)}'


def test_fremde_daten_nicht_erreichbar(url, browser):
  """Kunde B sieht und ändert nichts von Kunde A (Bestellungen, Pläne, Support-Anfragen)."""
  a, b = Api(url), Api(url)
  neues_konto(a)
  neues_konto(b)
  a('shop/cart.php', {'action': 'add', 'product_id': 1})
  bestellung = {
    'first_name': 'Anna', 'last_name': 'A', 'email': 'anna@example.ch', 'phone': '079 123 45 67',
    'street': 'Weg 1', 'zip': '8225', 'city': 'Siblingen', 'payment_method': 'Rechnung',
    'terms': True, 'privacy': True, 'account': True}
  status, antwort = a('shop/order.php', bestellung)
  assert status == 201, f'Bestellung A: {status} {antwort}'
  bestell_nr = antwort['order_id']
  status, plaene = a('ernaehrungsplan/saved_plans.php', {'action': 'save', 'condition_ids': [1], 'animal': 'Hund', 'pet_name': 'Bello'})
  assert status == 200, f'Plan A: {status} {plaene}'
  plan_nr = plaene['plans'][0]['plan_id']
  status, antwort = a('support/tickets.php', {'action': 'create', 'category': 'Bestellung', 'subject': 'Frage A',
                                              'message': 'Hallo', 'order_id': bestell_nr, 'website': '', 'account': True})
  assert status == 201, f'Anfrage A: {status} {antwort}'  # neues Konto: Support-Limit zählt pro Konto
  ticket_nr = antwort['ticket_id']

  assert b('shop/orders.php')[1]['orders'] == [], 'B sieht Bestellungen von A'
  status, _ = b('ernaehrungsplan/saved_plans.php', {'action': 'delete', 'plan_id': plan_nr})
  assert len(a('ernaehrungsplan/saved_plans.php')[1]['plans']) == 1, 'B konnte den Plan von A löschen'
  if ticket_nr:
    status, antwort = b('support/tickets.php', {'action': 'reply', 'ticket_id': ticket_nr, 'message': 'Fremd'})
    assert status == 404, f'B kann auf die Anfrage von A antworten: {status} {antwort}'
  status, antwort = b('support/tickets.php', {'action': 'create', 'category': 'Bestellung', 'subject': 'Fremd',
                                              'message': 'x', 'order_id': bestell_nr, 'website': '', 'account': True})
  assert status == 422, f'B kann die Bestellung von A anhängen: {status} {antwort}'
  assert b('support/tickets.php')[1]['tickets'] == [], 'B sieht Anfragen von A'
  # Admin-Bereich: Kundenkonto ohne Admin-Login → 401, auch mit erfundenem CSRF-Token
  for pfad in ('admin/admin_db.php?action=tables', 'admin/support.php', 'admin/sql_editor.php', 'admin/wartung.php'):
    status, _ = b(pfad)
    assert status == 401, f'{pfad} für Kunden offen: {status}'
  status, _ = b('admin/wartung.php', {'action': 'an'}, {'X-CSRF-Token': 'x'})
  assert status == 401, f'Wartung von Kunden schaltbar: {status}'


def support_daten(betreff, angemeldet=False):
  """Formular-Daten einer neuen Support-Anfrage (Gast mit Name/E-Mail, angemeldet ohne)."""
  absender = {'account': True} if angemeldet else {'name': 'Gast', 'email': 'gast@example.ch'}
  return {'action': 'create', 'category': 'Sonstiges', 'subject': betreff, 'message': 'Test', 'website': '', **absender}


def support_anfrage(api, betreff, angemeldet=False, header=None):
  """Neue Support-Anfrage senden; Antwort: HTTP-Status."""
  return api('support/tickets.php', support_daten(betreff, angemeldet), header)[0]


def neuer_kunde(url, ip):
  """Frisches, angemeldetes Konto, dessen Anfragen von der Adresse ip kommen."""
  kunde = Api(url, ip)
  neues_konto(kunde)
  return kunde


def test_registrierung_grenze_pro_ip(url, browser):
  """Wegwerf-Konten: Von einer IP gehen höchstens REGISTRIERUNG_MAX_PRO_IP neue Konten in 15 Minuten,
  danach 429. Eine andere IP ist davon nicht betroffen. Eigene Zufalls-IP, also auch bei Wiederholung."""
  ip = fremde_ip()
  for nr in range(REGISTRIERUNG_MAX_PRO_IP):
    status, antwort = registrieren(Api(url, ip), neue_email())
    assert status == 201, f'Registrierung {nr + 1}: {status} {antwort}'
  status, antwort = registrieren(Api(url, ip), neue_email())
  assert status == 429 and 'Minuten' in antwort['error'], f'keine Grenze pro IP: {status} {antwort}'
  status, _ = registrieren(Api(url, fremde_ip()), neue_email())
  assert status == 201, f'andere IP gesperrt: {status}'


def test_support_grenze_angemeldet_pro_konto(url, browser):
  """Schulklasse an einer IP: Gäste dieser IP sind nach SUPPORT_MAX_PER_HOUR Anfragen gebremst, ein
  angemeldeter Kunde derselben IP kann trotzdem schreiben (zählt nur pro Konto, auch dort höchstens 5)."""
  ip = fremde_ip()
  gast = Api(url, ip)
  for nr in range(SUPPORT_MAX_PER_HOUR):
    assert support_anfrage(gast, f'Gast {nr}') == 201, f'Gast-Anfrage {nr + 1} abgelehnt'
  assert support_anfrage(gast, 'Gast zu viel') == 429, 'Gast-Grenze pro IP fehlt'
  kunde = neuer_kunde(url, ip)
  for nr in range(SUPPORT_MAX_PER_HOUR):
    status = support_anfrage(kunde, f'Kunde {nr}', angemeldet=True)
    assert status == 201, f'angemeldete Anfrage {nr + 1}: {status} (zählt die IP der Gäste mit?)'
  assert support_anfrage(kunde, 'Kunde zu viel', angemeldet=True) == 429, 'Grenze pro Konto fehlt'
  assert support_anfrage(Api(url, fremde_ip()), 'anderer Gast') == 201, 'Konto-Anfragen sperren Gäste mit'


def salve(url, ip, pfad, daten, cookies):
  """Eine Anfrage pro Eintrag in cookies, alle im selben Augenblick: Jede wird bis auf das letzte Byte gesendet,
  dann kommen alle letzten Bytes zusammen (so trifft ein Angreifer die Lücke zwischen Zählen und Speichern).
  Antwort: Liste der HTTP-Status."""
  ziel = urllib.parse.urlsplit(url)
  text = json.dumps(daten).encode()
  leitungen = []
  for cookie in cookies:
    leitung = socket.create_connection((ziel.hostname, ziel.port), timeout=60, source_address=(ip, 0))
    kopf = (f'POST /api/{pfad} HTTP/1.1\r\nHost: {ziel.netloc}\r\nContent-Type: application/json\r\n'
            f'Content-Length: {len(text)}\r\nCookie: {cookie}\r\nConnection: close\r\n\r\n')
    leitung.sendall(kopf.encode() + text[:-1])
    leitungen.append(leitung)
  time.sleep(SALVE_WARTEN_S)
  for leitung in leitungen:
    leitung.sendall(text[-1:])
  antworten = []
  for leitung in leitungen:
    with leitung, leitung.makefile('rb') as antwort:
      antworten.append(int(antwort.readline().split()[1]))
  return antworten


def sitzungen(url, email, anzahl):
  """So viele eigene Sitzungen (Cookies) desselben Kontos: Anfragen derselben Sitzung reiht PHP hintereinander."""
  cookies = []
  for _ in range(anzahl):
    daten = json.dumps({'email': email, 'password': PASSWORT}).encode()
    status, kopf, _ = roh(url + '/api/konto/login.php', daten, {'Content-Type': 'application/json'})
    assert status == 200, f'Anmeldung: {status}'
    cookies.append(kopf.get_all('Set-Cookie')[-1].split(';')[0])
  return cookies


def test_apache_support_grenze_gleichzeitig(url, browser):
  """Viele Support-Anfragen im selben Augenblick (nur Apache verarbeitet sie parallel): Gast und Konto kommen
  trotzdem nur SUPPORT_MAX_PER_HOUR Mal durch. Vorher waren es bis zu 26 von 30."""
  if not APACHE:
    return
  gast = salve(APACHE, fremde_ip(), 'support/tickets.php', support_daten('Salve'), ['a=b'] * SALVE_ANFRAGEN)
  assert gast.count(201) == SUPPORT_MAX_PER_HOUR and set(gast) == {201, 429}, f'Gast: {gast}'

  email = neues_konto(Api(APACHE, fremde_ip()))
  konto = salve(APACHE, fremde_ip(), 'support/tickets.php', support_daten('Salve', angemeldet=True),
                sitzungen(APACHE, email, SALVE_ANFRAGEN))
  assert konto.count(201) == SUPPORT_MAX_PER_HOUR and set(konto) == {201, 429}, f'Konto: {konto}'


def support_antwort(api, ticket_id):
  """Nachricht des Kunden zu einer Anfrage; Antwort: HTTP-Status."""
  return api('support/tickets.php', {'action': 'reply', 'ticket_id': ticket_id, 'message': 'Test'})[0]


def test_apache_support_antworten_gleichzeitig(url, browser):
  """Viele Antworten im selben Augenblick auf eine Anfrage mit einem letzten freien Platz: Genau eine kommt durch.
  Vorher kamen mehrere an SUPPORT_MAX_MESSAGES vorbei, ohne Prozeduren gab es dazu Serverfehler (Deadlock)."""
  if not APACHE:
    return
  kunde = Api(APACHE, fremde_ip())
  email = neues_konto(kunde)
  assert support_anfrage(kunde, 'Antworten-Salve', angemeldet=True) == 201
  ticket_id = kunde('support/tickets.php')[1]['tickets'][0]['ticket_id']
  for nr in range(2, SUPPORT_MAX_MESSAGES):
    assert support_antwort(kunde, ticket_id) == 200, f'Nachricht {nr} abgelehnt'
  antworten = salve(APACHE, fremde_ip(), 'support/tickets.php',
                    {'action': 'reply', 'ticket_id': ticket_id, 'message': 'Salve'},
                    sitzungen(APACHE, email, SALVE_ANFRAGEN))
  assert antworten.count(200) == 1 and set(antworten) == {200, 400}, antworten
  nachrichten = kunde('support/tickets.php')[1]['tickets'][0]['messages']
  assert len(nachrichten) == SUPPORT_MAX_MESSAGES, f'{len(nachrichten)} Nachrichten'


def test_support_liste_eines_kontos_begrenzt(url, browser):
  """Ein Konto mit Unmengen Nachrichten darf „Meine Support-Anfragen“ nicht zum Absturz bringen (vorher war bei rund
  100 vollen Anfragen der Arbeitsspeicher voll). Auch auf eine Anfrage, die nicht mehr in die Liste passt, kann der
  Kunde antworten. Die vielen Nachrichten legt der Test über die Admin-Datenbankverwaltung an (dauert etwas)."""
  if not ADMIN_EMAIL:
    return
  kunde = Api(url, fremde_ip())
  neues_konto(kunde)
  assert support_anfrage(kunde, 'alt', angemeldet=True) == 201
  assert support_anfrage(kunde, 'voll', angemeldet=True) == 201
  alt, voll = sorted(t['ticket_id'] for t in kunde('support/tickets.php')[1]['tickets'])
  admin, header = admin_api(url)
  try:
    for _ in range(SUPPORT_LISTE_MAX_NACHRICHTEN - 1):  # die erste Nachricht kam mit der Anfrage
      zeile_anlegen(admin, header, 'support_messages', {'ticket_id': voll, 'sender': 'kunde', 'message': 'x'})
    status, antwort = kunde('support/tickets.php')
    assert status == 200, status
    laengen = {t['ticket_id']: len(t['messages']) for t in antwort['tickets']}
    assert laengen == {voll: SUPPORT_LISTE_MAX_NACHRICHTEN}, f'Nachrichten pro Anfrage: {laengen}'
    assert support_antwort(kunde, alt) == 200, 'Antwort auf ältere Anfrage geht nicht'
  finally:
    for ticket_id in (alt, voll):
      admin('admin/support.php', {'action': 'delete', 'ticket_id': ticket_id}, header)


def test_gefaelschte_ip_kopfzeilen_wirkungslos(url, browser):
  """Selbst geschriebene Proxy-Kopfzeilen geben keine neue Adresse: Die Gast-Grenze pro IP bleibt."""
  gast = Api(url, fremde_ip())
  namen = ('X-Forwarded-For', 'X-Real-IP', 'Client-IP', 'Forwarded', 'CF-Connecting-IP')
  antworten = [support_anfrage(gast, 'Kopfzeile', header={name: f'203.0.113.{nr}' for name in namen})
               for nr in range(1, SUPPORT_MAX_PER_HOUR + 2)]
  assert antworten == [201] * SUPPORT_MAX_PER_HOUR + [429], antworten


# Gibt pro IP-Adresse (Argumente ab 2) den Namen ihrer Zähler-Datei aus
ZAEHLER_PHP = """<?php
const DB_NAME = 'test', DB_PASS = '';
require $argv[1];
foreach (array_slice($argv, 2) as $ip) {
  $_SERVER['REMOTE_ADDR'] = $ip;
  echo basename(login_bremse_ip_datei()), "\n";
}
"""


def test_ipv6_grenze_pro_netz(url, browser):
  """IPv6: Ein Anschluss hat 2^64 Adressen (Netz /64). Alle zählen zusammen, sonst umgeht ein Angreifer mit
  jeder Anfrage die Grenze. Andere Netze und IPv4 (auch als ::ffff:… gemeldet) bleiben getrennt."""
  if not PHP:
    return
  adressen = ['2001:db8:1:2::1', '2001:db8:1:2:aaaa:bbbb:cccc:dddd', '2001:db8:1:3::1',
              '203.0.113.7', '::ffff:203.0.113.7', '::ffff:203.0.113.8']
  with tempfile.TemporaryDirectory() as ordner:
    skript = Path(ordner) / 'zaehler.php'
    skript.write_text(ZAEHLER_PHP, encoding='utf-8')
    bremse = Path(__file__).resolve().parents[2] / 'includes' / 'anmelde_bremse.php'
    lauf = subprocess.run([PHP] + (['-c', PHP_INI] if PHP_INI else []) + [str(skript), str(bremse), *adressen],
                          capture_output=True, text=True, timeout=30)
  dateien = lauf.stdout.split()
  assert len(dateien) == len(adressen), (lauf.stdout, lauf.stderr)
  netz_a, netz_a2, netz_b, v4, v4_als_v6, v4_andere = dateien
  assert netz_a == netz_a2, 'zweite Adresse im gleichen IPv6-Netz hat einen eigenen Zähler'
  assert v4 == v4_als_v6, 'gleiche IPv4-Adresse als ::ffff:… hat einen eigenen Zähler'
  assert len({netz_a, netz_b, v4, v4_andere}) == 4, 'fremde Anschlüsse teilen sich einen Zähler'


def test_support_grenze_viele_konten_ein_anschluss(url, browser):
  """Viele Wegwerf-Konten: Alle Konten eines Anschlusses senden zusammen höchstens SUPPORT_MAX_PRO_ANSCHLUSS
  Anfragen in 15 Minuten. Ein Kunde an einem anderen Anschluss kann weiter schreiben."""
  ip = fremde_ip()
  for konto in range(SUPPORT_MAX_PRO_ANSCHLUSS // SUPPORT_MAX_PER_HOUR):
    kunde = neuer_kunde(url, ip)
    for nr in range(SUPPORT_MAX_PER_HOUR):
      status = support_anfrage(kunde, f'Konto {konto} Nr {nr}', angemeldet=True)
      assert status == 201, f'Konto {konto + 1}, Anfrage {nr + 1}: {status}'
  assert support_anfrage(neuer_kunde(url, ip), 'Anschluss zu viel', angemeldet=True) == 429, 'Grenze pro Anschluss fehlt'
  fremder = neuer_kunde(url, fremde_ip())
  assert support_anfrage(fremder, 'anderer Anschluss', angemeldet=True) == 201, 'anderer Anschluss gesperrt'


def test_support_antworten_grenze_pro_anschluss(url, browser):
  """Antworten: Alle Konten eines Anschlusses schreiben zusammen höchstens SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS
  Nachrichten in 15 Minuten. Das zweite Konto dort ist mit gebremst, neue Anfragen und andere Anschlüsse nicht."""
  ip = fremde_ip()
  vielschreiber, nachbar, fremder = neuer_kunde(url, ip), neuer_kunde(url, ip), neuer_kunde(url, fremde_ip())
  for nr in range(SUPPORT_MAX_PER_HOUR):
    assert support_anfrage(vielschreiber, f'Verlauf {nr}', angemeldet=True) == 201
  assert support_anfrage(nachbar, 'Nachbar', angemeldet=True) == 201, 'neue Anfrage des zweiten Kontos'
  assert support_anfrage(fremder, 'Fremder', angemeldet=True) == 201
  eigene = [t['ticket_id'] for t in vielschreiber('support/tickets.php')[1]['tickets']]
  for nr in range(SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS):
    status = support_antwort(vielschreiber, eigene[nr % len(eigene)])
    assert status == 200, f'Antwort {nr + 1}: {status}'
  ticket_id = nachbar('support/tickets.php')[1]['tickets'][0]['ticket_id']
  status, antwort = nachbar('support/tickets.php', {'action': 'reply', 'ticket_id': ticket_id, 'message': 'zu viel'})
  assert status == 429 and 'Minuten' in antwort['error'], f'Grenze pro Anschluss fehlt: {status}'
  assert support_anfrage(nachbar, 'neue Anfrage', angemeldet=True) == 201, 'Antworten sperren neue Anfragen mit'
  fremdes = fremder('support/tickets.php')[1]['tickets'][0]['ticket_id']
  assert support_antwort(fremder, fremdes) == 200, 'anderer Anschluss gesperrt'


def test_abgelehnte_antworten_sperren_nachbarn_nicht(url, browser):
  """Antworten auf eine volle Anfrage werden abgelehnt und zählen nicht zur Grenze pro Anschluss. Vorher konnte ein
  Konto mit einer einzigen vollen Anfrage alle anderen Kunden am gleichen Anschluss sperren."""
  ip = fremde_ip()
  stoerer, nachbar = neuer_kunde(url, ip), neuer_kunde(url, ip)
  for kunde in (stoerer, nachbar):
    assert support_anfrage(kunde, 'Anfrage', angemeldet=True) == 201
  volle, andere = (k('support/tickets.php')[1]['tickets'][0]['ticket_id'] for k in (stoerer, nachbar))
  antworten = [support_antwort(stoerer, volle) for _ in range(SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS)]
  frei = SUPPORT_MAX_MESSAGES - 1  # die erste Nachricht kam mit der Anfrage
  assert antworten == [200] * frei + [400] * (len(antworten) - frei), antworten
  assert support_antwort(nachbar, andere) == 200, 'abgelehnte Antworten sperren den Nachbarn'


def test_sql_editor_nur_ein_call(url, browser):
  """SQL-Editor: nur genau ein CALL einer sp_-Prozedur, Werte nur über Platzhalter."""
  if not ADMIN_EMAIL:
    return
  api, _ = admin_api(url)
  csrf = api('admin/sql_editor.php')[1]['csrf']
  boese = [
    "CALL sp_faq_liste(); DROP TABLE faq",
    "CALL sp_faq_liste() /* x */; SELECT 1",
    "SELECT * FROM users",
    "CALL sp_faq_liste()\nDELETE FROM faq",
    "CALL sp_benutzer_suchen('a' OR 1=1)",
    "CALL sp_benutzer_suchen(@x:=1)",
    "CALL mysql.sp_x()",
    "CALL sp_faq_liste/**/()",
    "CALL sp_umsatz_pro_produkt(); CALL sp_faq_liste()",
    "CALL sp_passwort_reset_einloesen('0000', 'klartext')",  # nur für die Website (würde Klartext speichern)
  ]
  for sql in boese:
    status, antwort = api('admin/sql_editor.php', {'sql': sql}, {'X-CSRF-Token': csrf})
    assert status == 400, f'{sql!r} wurde angenommen: {status} {antwort}'
  # Text mit SQL darin bleibt ein Wert (Platzhalter), nichts wird ausgeführt
  status, antwort = api('admin/sql_editor.php', {'sql': "CALL sp_benutzer_suchen('x'' OR ''1''=''1')"}, {'X-CSRF-Token': csrf})
  assert status == 200 and antwort['results'][0]['rows'] == [], f'Wert wurde als SQL gedeutet: {status} {antwort}'
  # Passwort-Hashes werden nie gezeigt
  status, antwort = api('admin/sql_editor.php', {'sql': f"CALL sp_benutzer_suchen('{ADMIN_EMAIL}')"}, {'X-CSRF-Token': csrf})
  spalten = antwort['results'][0]['columns']
  zeile = antwort['results'][0]['rows'][0]
  assert zeile[spalten.index('password_hash')].startswith('•'), 'Passwort-Hash sichtbar'


# ---------------------------------------------------------------------------
# Nur mit TEST_LEERLAUF_URL: Abmeldung nach Leerlauf

def test_leerlauf_meldet_ab(url, browser):
  """Kunde macht länger als die Leerlauf-Grenze nichts → abgemeldet (401), Warenkorb bleibt im Konto."""
  if not LEERLAUF:
    return
  api = Api(LEERLAUF)
  email = neues_konto(api)
  assert api('shop/cart.php', {'action': 'add', 'product_id': 1, 'quantity': 2})[0] == 200
  time.sleep(LEERLAUF_S + 1.5)
  status, antwort = api('shop/cart.php')
  assert status == 401, f'nach Leerlauf noch angemeldet: {status} {antwort}'
  assert api('konto/session.php')[1].get('user') is None
  status, _ = api('konto/login.php', {'email': email, 'password': PASSWORT})
  assert status == 200
  assert api('shop/cart.php')[1]['items'] == {'1': 2}, 'Warenkorb muss im Konto bleiben'


def test_aktiv_bleibt_angemeldet(url, browser):
  """Wer regelmässig etwas macht, bleibt angemeldet, auch länger als die Grenze insgesamt."""
  if not LEERLAUF:
    return
  api = Api(LEERLAUF)
  neues_konto(api)
  for _ in range(3):
    time.sleep(LEERLAUF_S / 2)
    status, antwort = api('shop/cart.php')
    assert status == 200, f'trotz Aktivität abgemeldet: {status} {antwort}'


def test_admin_leerlauf_meldet_ab(url, browser):
  """Auch der Admin-Bereich meldet nach Leerlauf ab."""
  if not LEERLAUF or not ADMIN_EMAIL:
    return
  api = Api(LEERLAUF)
  assert api('admin/admin_login.php', {'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORT})[0] == 200
  assert api('admin/admin_db.php?action=tables')[0] == 200
  time.sleep(LEERLAUF_S + 1.5)
  assert api('admin/admin_db.php?action=tables')[0] == 401


# Nur mit Apache (TEST_APACHE_URL): .htaccess-Regeln

GESPERRT = ['/.git/config', '/.gitignore', '/.htaccess', '/README.md', '/STAND.md', '/includes/config.php',
            '/includes/config.local.php', '/includes/support.php', '/database/schema.sql', '/database/procedures.sql',
            '/tools/tests/run.py', '/archiv/', '/docs/', '/wartung.aus', '/Tierfutter-Shop.code-workspace',
            '/backup.sql', '/alt.bak', '/fehler.log', '/assets/', '/includes/anmelde_bremse.php',
            '/includes/datenschutz.php', '/includes/mail.php', '/includes/wartung_vorschau.php', '/includes/wartung-vorschau/']


def test_apache_geheime_dateien_gesperrt(url, browser):
  """Interne Dateien (Git, Doku, Zugangsdaten, SQL, Sicherungen, Ordner-Listen) sind nicht abrufbar."""
  if not APACHE:
    return
  for pfad in GESPERRT:
    status, _, text = roh(APACHE + pfad)
    assert status in (403, 404), f'{pfad} ist abrufbar: {status}'
    assert b'DB_PASS' not in text and b'[core]' not in text, f'{pfad} zeigt Inhalt'


def test_apache_sicherheits_kopfzeilen(url, browser):
  """Seiten senden CSP, nosniff, Frame-Schutz, Referrer- und Permissions-Policy.
  (API-Antworten: nosniff setzt PHP selbst, siehe test_api_antwort_nicht_als_html.)"""
  if not APACHE:
    return
  for pfad in ('/', '/admin.html', '/datenschutz.html', '/404-gibt-es-nicht'):
    status, kopf, _ = roh(APACHE + pfad)
    assert status in (200, 404), f'{pfad}: {status}'
    csp = kopf.get('Content-Security-Policy') or ''
    for teil in ("default-src 'self'", "object-src 'none'", "frame-ancestors 'self'", "base-uri 'self'"):
      assert teil in csp, f'{pfad}: CSP ohne {teil}: {csp!r}'
    assert kopf.get('X-Content-Type-Options') == 'nosniff', f'{pfad}: nosniff fehlt'
    assert kopf.get('X-Frame-Options') == 'SAMEORIGIN', f'{pfad}: X-Frame-Options fehlt'
    assert kopf.get('Referrer-Policy'), f'{pfad}: Referrer-Policy fehlt'
    assert kopf.get('Permissions-Policy'), f'{pfad}: Permissions-Policy fehlt'


def test_apache_wartung_nicht_mit_eigenem_cookie_umgehen(url, browser):
  """Wartung an: Ein selbst gesetztes Cookie tf_vorschau=1 zeigt den Shop NICHT, das Cookie des Admins schon."""
  if not APACHE or not ADMIN_EMAIL:
    return
  admin, _ = admin_api(APACHE)
  csrf = admin('admin/wartung.php')[1]['csrf']
  status, antwort = admin('admin/wartung.php', {'action': 'an'}, {'X-CSRF-Token': csrf})
  assert status == 200 and antwort['aktiv'], f'Wartung einschalten: {status} {antwort}'
  try:
    for cookie in ('', 'tf_vorschau=1', 'tf_vorschau=' + 'a' * 64):
      status, _, _ = roh(APACHE + '/', header={'Cookie': cookie} if cookie else {})
      assert status == 503, f'Shop trotz Wartung sichtbar mit Cookie {cookie!r}: {status}'
      status, _, _ = roh(APACHE + '/api/shop/products.php', header={'Cookie': cookie} if cookie else {})
      assert status == 503, f'Shop-API trotz Wartung offen mit Cookie {cookie!r}: {status}'
    vorschau = next((c for c in admin.opener.handlers if hasattr(c, 'cookiejar')), None).cookiejar
    werte = {c.name: c.value for c in vorschau}
    assert len(werte.get('tf_vorschau', '')) == 64, f'Admin hat kein Vorschau-Cookie: {werte}'
    status, _, _ = roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + werte['tf_vorschau']})
    assert status == 200, f'Admin-Vorschau geht nicht: {status}'
    status, _ = admin('shop/products.php')
    assert status == 200, f'Admin-Vorschau der API geht nicht: {status}'
  finally:
    status, antwort = admin('admin/wartung.php', {'action': 'aus'}, {'X-CSRF-Token': csrf})
    assert status == 200 and not antwort['aktiv'], f'Wartung ausschalten: {status} {antwort}'
  status, _, _ = roh(APACHE + '/')
  assert status == 200, f'Nach der Wartung nicht erreichbar: {status}'


def vorschau_wert(api):
  """Wert des Vorschau-Cookies im Cookie-Speicher dieser Api (leer = keins)."""
  speicher = next(h for h in api.opener.handlers if hasattr(h, 'cookiejar')).cookiejar
  return next((c.value for c in speicher if c.name == 'tf_vorschau'), '')


def test_apache_abmelden_entzieht_wartungs_vorschau(url, browser):
  """Admin meldet sich während der Wartung ab: Sein altes Vorschau-Cookie zeigt den Shop nicht mehr
  (geteiltes Gerät: die nächste Person soll nicht hineinkommen)."""
  if not APACHE or not ADMIN_EMAIL:
    return
  admin, _ = admin_api(APACHE)
  csrf = admin('admin/wartung.php')[1]['csrf']
  assert admin('admin/wartung.php', {'action': 'an'}, {'X-CSRF-Token': csrf})[1]['aktiv']
  try:
    alt = vorschau_wert(admin)
    assert len(alt) == 64, 'Admin hat kein Vorschau-Cookie'
    assert roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + alt})[0] == 200
    assert admin('konto/logout.php', {})[0] == 200
    status, _, _ = roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + alt})
    assert status == 503, f'altes Vorschau-Cookie zeigt den Shop nach dem Abmelden noch: {status}'
  finally:
    admin, _ = admin_api(APACHE)
    csrf = admin('admin/wartung.php')[1]['csrf']
    assert not admin('admin/wartung.php', {'action': 'aus'}, {'X-CSRF-Token': csrf})[1]['aktiv']


def test_leerlauf_entzieht_wartungs_vorschau(url, browser):
  """Admin mit Wartungs-Vorschau macht länger als die Leerlauf-Grenze nichts: Die nächste Anfrage meldet ab
  und löscht dabei auch das Vorschau-Cookie (wie der Abmelde-Knopf). Läuft mit php -S, die .htaccess braucht es nicht."""
  if not LEERLAUF or not ADMIN_EMAIL:
    return
  admin, header = admin_api(LEERLAUF)
  assert admin('admin/wartung.php', {'action': 'an'}, header)[1]['aktiv']
  try:
    assert len(vorschau_wert(admin)) == 64, 'Admin hat kein Vorschau-Cookie'
    time.sleep(LEERLAUF_S + 1.5)
    assert admin('konto/session.php')[1].get('user') is None, 'nach Leerlauf noch angemeldet'
    assert vorschau_wert(admin) == '', 'Vorschau-Cookie nach der Leerlauf-Abmeldung noch da'
  finally:
    admin, header = admin_api(LEERLAUF)
    assert not admin('admin/wartung.php', {'action': 'aus'}, header)[1]['aktiv']


def wartung_mit_vorschau(fn):
  """Wartung an, fn(admin, schluessel) ausführen, Wartung wieder aus (auch bei Fehlern)."""
  admin, _ = admin_api(APACHE)
  csrf = admin('admin/wartung.php')[1]['csrf']
  assert admin('admin/wartung.php', {'action': 'an'}, {'X-CSRF-Token': csrf})[1]['aktiv']
  try:
    schluessel = vorschau_wert(admin)
    assert len(schluessel) == 64, 'Admin hat kein Vorschau-Cookie'
    assert roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + schluessel})[0] == 200
    fn(admin, schluessel)
  finally:
    admin, _ = admin_api(APACHE)
    csrf = admin('admin/wartung.php')[1]['csrf']
    assert not admin('admin/wartung.php', {'action': 'aus'}, {'X-CSRF-Token': csrf})[1]['aktiv']


def test_apache_admin_abmelden_entzieht_wartungs_vorschau(url, browser):
  """Admin klickt in admin.html auf Abmelden (admin_login.php logout): Der Vorschau-Schlüssel gilt nicht mehr."""
  if not APACHE or not ADMIN_EMAIL:
    return
  def ablauf(admin, schluessel):
    assert admin('admin/admin_login.php', {'action': 'logout'})[0] == 200
    status = roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + schluessel})[0]
    assert status == 503, f'Vorschau gilt nach dem Admin-Abmelden noch: {status}'
  wartung_mit_vorschau(ablauf)


def test_apache_vorschau_nur_mit_admin_sitzung(url, browser):
  """Geteiltes Gerät, Browser geschlossen (Sitzung weg, Vorschau-Cookie noch da): Beim nächsten Laden
  der Seite (api/konto/session.php) verliert der Schlüssel seine Gültigkeit. Das Cookie selbst endet
  mit dem Browser (kein Ablaufdatum)."""
  if not APACHE or not ADMIN_EMAIL:
    return
  def ablauf(admin, schluessel):
    speicher = next(h for h in admin.opener.handlers if hasattr(h, 'cookiejar')).cookiejar
    cookie = next(c for c in speicher if c.name == 'tf_vorschau')
    assert cookie.expires is None, 'Vorschau-Cookie überlebt das Schliessen des Browsers'
    assert roh(APACHE + '/api/konto/session.php', header={'Cookie': 'tf_vorschau=' + schluessel})[0] == 200
    status = roh(APACHE + '/', header={'Cookie': 'tf_vorschau=' + schluessel})[0]
    assert status == 503, f'Vorschau gilt ohne Admin-Sitzung noch: {status}'
  wartung_mit_vorschau(ablauf)


def test_apache_admin_kommt_nach_abmelden_in_der_wartung_wieder_hinein(url, browser):
  """Quang 27.12.2026: Wartung an, im Shop abgemeldet → kein Weg zurück. Jetzt: Abmelden zeigt die
  Wartungsseite, ihr Link führt zum Admin-Login, dort anmelden und Wartung beenden geht."""
  if not APACHE or not ADMIN_EMAIL:
    return
  def ablauf(admin, schluessel):
    seite = admin_seite(APACHE, browser)
    seite.wait_for_selector('#maintToggle:has-text("Wartung beenden")')  # erst dann gibt es die Vorschau
    seite.goto(APACHE + '/')
    seite.click('#accountBtn')
    seite.click('#logoutBtn')
    seite.wait_for_selector('text=Wir sind gleich wieder für dich da')
    seite.click('text=Im Admin-Bereich anmelden')
    admin_anmelden(seite)
    seite.click('#maintToggle')
    seite.wait_for_selector('#maintToggle:has-text("Wartung einschalten")')
    assert roh(APACHE + '/')[0] == 200, 'Shop nach dem Beenden der Wartung nicht offen'
  wartung_mit_vorschau(ablauf)


def test_apache_kunde_kann_sich_in_der_wartung_abmelden(url, browser):
  """Geteiltes Gerät: Die Wartung beginnt, während ein Kunde angemeldet ist. Abmelden muss trotzdem gehen,
  vorher kam 503 und die Sitzung blieb offen. Der übrige Shop bleibt zu."""
  if not APACHE or not ADMIN_EMAIL:
    return
  kunde = Api(APACHE)
  neues_konto(kunde)
  def ablauf(admin, schluessel):
    status, antwort = kunde('konto/logout.php', {})
    assert status == 200 and antwort['wartung'], f'Abmelden in der Wartung: {status} {antwort}'
    assert kunde('konto/session.php')[1]['user'] is None, 'Kunde nach dem Abmelden noch angemeldet'
    for pfad in ('konto/login.php', 'konto/register.php', 'shop/products.php'):
      assert kunde(pfad, {})[0] == 503, f'{pfad} trotz Wartung offen'
  wartung_mit_vorschau(ablauf)


def aus_browser_speicher(seite):
  """Zurück-Knopf nachstellen: Playwright schaltet den Seiten-Speicher von Chrome (bfcache) ab, darum
  dasselbe Ereignis von Hand auslösen, das Chrome beim Zurückholen einer Seite schickt."""
  seite.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true }))")


def abmelden_neben_der_seite(seite, url):
  """Sitzung dieses Browsers beenden, ohne dass die offene Seite davon weiss."""
  antwort = seite.context.request.post(url + '/api/konto/logout.php', data={})
  assert antwort.status == 200, f'Abmelden: {antwort.status}'


def test_zurueck_nach_abmelden_zeigt_keine_admin_daten(url, browser):
  """Admin-Bereich → Shop → abmelden → Zurück: Chrome zeigte die alte Admin-Seite samt Kundendaten."""
  if not ADMIN_EMAIL:
    return
  seite = admin_seite(url, browser)
  seite.click('[data-table="users"]')
  seite.wait_for_selector(f'#adminMain >> text={ADMIN_EMAIL}')
  aus_browser_speicher(seite)  # noch angemeldet: Seite bleibt benutzbar
  seite.wait_for_function("document.body.style.visibility === ''")
  assert seite.is_visible(f'#adminMain >> text={ADMIN_EMAIL}'), 'angemeldeter Admin verliert die Ansicht'
  abmelden_neben_der_seite(seite, url)
  aus_browser_speicher(seite)
  seite.wait_for_selector('#adminLogin', timeout=5000)
  assert ADMIN_EMAIL not in seite.content(), 'Kundendaten nach dem Abmelden noch in der Seite'


def test_admin_abmelden_entfernt_daten_und_meldet_fehler(url, browser):
  """Abmelden im Admin-Bereich: Klappt es nicht, steht das da (vorher sah es abgemeldet aus, die Sitzung
  lief weiter). Klappt es, sind auch die geladenen Kundendaten aus der Seite weg."""
  if not ADMIN_EMAIL:
    return
  seite = admin_seite(url, browser)
  seite.click('[data-table="users"]')
  seite.wait_for_selector(f'#adminMain >> text={ADMIN_EMAIL}')
  seite.route('**/admin_login.php', lambda r: r.abort())
  seite.click('#logoutAdmin')
  seite.wait_for_selector('#toast:has-text("Abmelden hat nicht geklappt")', timeout=5000)
  assert seite.is_visible('#adminMain'), 'sieht abgemeldet aus, obwohl die Sitzung noch läuft'
  seite.unroute('**/admin_login.php')
  seite.click('#logoutAdmin')
  seite.wait_for_selector('#adminLogin', timeout=5000)
  assert ADMIN_EMAIL not in seite.content(), 'Kundendaten nach dem Abmelden noch in der Seite'


def test_zurueck_nach_abmelden_zeigt_kein_kundenkonto(url, browser):
  """Shop: abgemeldet, dann Zurück auf eine früher geöffnete Shop-Seite → kein Konto mehr zu sehen."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.wait_for_selector('#accountBtn')
  aus_browser_speicher(seite)  # noch angemeldet: nichts ändert sich
  seite.wait_for_timeout(WARTE_MS)
  assert seite.is_visible('#accountBtn'), 'angemeldeter Kunde wurde abgemeldet'
  abmelden_neben_der_seite(seite, url)
  aus_browser_speicher(seite)
  seite.wait_for_selector('#loginBtn', timeout=5000)
  assert not seite.is_visible('#accountBtn'), 'Konto nach dem Abmelden noch sichtbar'


def test_apache_wartung_shop_anmeldefenster_fuehrt_admin_zum_admin_login(url, browser):
  """Admin war im Shop, die Sitzung ist abgelaufen (Leerlauf, hier: Sitzungs-Cookie weg). Der Shop nimmt in
  der Wartung keine Anmeldung an: Das Anmeldefenster zeigt darum den Weg zum Admin-Login, dort geht es weiter.
  „Passwort vergessen?“ schickt nicht zum Support-Formular, das in der Wartung auch zu ist."""
  if not APACHE or not ADMIN_EMAIL:
    return
  def ablauf(admin, schluessel):
    seite = admin_seite(APACHE, browser)
    seite.wait_for_selector('#maintToggle:has-text("Wartung beenden")')
    seite.goto(APACHE + '/')
    seite.wait_for_selector('#accountBtn:visible')
    seite.context.clear_cookies(name='PHPSESSID')
    seite.click('#products .add >> nth=0')
    seite.click('#loginBtn')
    assert not seite.is_visible('#authTeam'), 'Admin-Link schon vor dem Versuch sichtbar'
    seite.fill('#email', ADMIN_EMAIL)
    seite.fill('#password', ADMIN_PASSWORT)
    seite.click('#authSubmit')
    seite.wait_for_selector('#authMessage:has-text("Wir aktualisieren gerade den Shop")')
    assert seite.is_visible('#authTeam a'), 'kein Weg zum Admin-Login im Anmeldefenster'
    seite.click('#forgotBtn')
    seite.click('#resetSubmit')
    seite.wait_for_selector('#resetMessage:has-text("Wir aktualisieren gerade den Shop")')
    assert not seite.is_visible('#resetSupport'), 'Support-Formular angeboten, obwohl es in der Wartung zu ist'
    seite.click('#resetBack')
    seite.fill('#password', ADMIN_PASSWORT)
    seite.click('#authSubmit')
    seite.click('#authTeam a')
    admin_anmelden(seite)
    seite.wait_for_selector('#maintToggle:has-text("Wartung beenden")')
  wartung_mit_vorschau(ablauf)


def test_apache_wartung_abmelden_im_offenen_shop_fenster(url, browser):
  """Shop-Fenster war schon offen, dann kam die Wartung: „Abmelden“ meldet wirklich ab (vorher blieb man
  angemeldet, am geteilten Gerät auch für die nächste Person) und zeigt die Wartungsseite."""
  if not APACHE or not ADMIN_EMAIL:
    return
  seite = browser.seite(APACHE + '/')
  im_browser_registrieren(seite)
  def ablauf(admin, schluessel):
    seite.click('#accountBtn')
    seite.click('#logoutBtn')
    seite.wait_for_selector('text=Wir sind gleich wieder für dich da', timeout=WARTE_MS * 5)
    nutzer = seite.evaluate("fetch('/api/konto/session.php').then(r => r.json())")['user']
    assert nutzer is None, 'nach dem Abmelden in der Wartung noch angemeldet'
  wartung_mit_vorschau(ablauf)


def test_apache_wartung_admin_login_erklaert_passwort_vergessen(url, browser):
  """Admin hat in der Wartung sein Passwort vergessen: Zurücksetzen geht nur im Shop, der ist zu.
  Der Admin-Login sagt, wie die Wartung ohne Anmeldung endet."""
  if not APACHE or not ADMIN_EMAIL:
    return
  def ablauf(admin, schluessel):
    seite = browser.seite(APACHE + '/')
    seite.click('text=Im Admin-Bereich anmelden')
    seite.wait_for_selector('#adminLogin')
    seite.click('text=Passwort vergessen?')
    hilfe = seite.inner_text('#adminForgot')
    assert 'wartung.an' in hilfe and 'wartung.aus' in hilfe, f'kein Ausweg bei vergessenem Passwort: {hilfe!r}'
  wartung_mit_vorschau(ablauf)


def test_abmelden_mit_falschem_vorschau_cookie_loescht_nichts(url, browser):
  """Ein Fremder schickt beim Abmelden einen erfundenen Cookie-Wert mit Pfad-Tricks: Es wird keine
  Datei ausserhalb der Schlüssel gelöscht (Seite und config.php laufen weiter)."""
  for wert in ('../../index.html', '../config.php', '..%2F..%2Findex.html', '/etc/passwd', '*'):
    status, _, _ = roh(url + '/api/konto/logout.php', b'{}',
                       {'Content-Type': 'application/json', 'Cookie': 'tf_vorschau=' + wert})
    assert status == 200, f'Abmelden mit Cookie {wert!r}: {status}'
  assert roh(url + '/index.html')[0] == 200
  assert roh(url + '/api/konto/session.php')[0] == 200


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
