"""Gemeinsame Bausteine für die Funktions-Tests (siehe run.py)."""
import functools, itertools, json, os, random, time, urllib.error, urllib.request, http.client, http.cookiejar

PASSWORT = 'geheim123'          # Passwort der Wegwerf-Testkonten (nur Test-DB)
WARTE_MS = 900                  # so lange auf eine Server-Antwort im Browser warten
_nummer = itertools.count(1)


def fremde_ip():
  """Zufällige Absender-Adresse im Bereich 127.x.x.x (ausser 127.0.0.1). Der Testserver sieht sie als
  REMOTE_ADDR: So zählen Tests für Grenzen pro IP eigene Zähler und sperren die anderen Tests nicht."""
  return f'127.{random.randint(1, 254)}.{random.randint(0, 255)}.{random.randint(1, 254)}'


class _VonIp(urllib.request.HTTPHandler):
  """Sendet über http.client mit fester Absender-Adresse (nur für http://, Testserver)."""

  def __init__(self, ip):
    super().__init__()
    self.ip = ip

  def http_open(self, req):
    return self.do_open(functools.partial(http.client.HTTPConnection, source_address=(self.ip, 0)), req)


class Api:
  """API-Aufrufe wie der Browser: JSON per POST, Session-Cookie bleibt erhalten.
  von_ip: eigene Absender-Adresse (siehe fremde_ip()), sonst 127.0.0.1.
  cookies: Cookies eines anderen Api-Objekts mitbenutzen (gleiche Session), sonst eigene."""

  def __init__(self, url, von_ip=None, cookies=None):
    self.url = url.rstrip('/')
    self.cookies = http.cookiejar.CookieJar() if cookies is None else cookies
    handler = [urllib.request.HTTPCookieProcessor(self.cookies)]
    if von_ip:
      handler.append(_VonIp(von_ip))
    self.opener = urllib.request.build_opener(*handler)

  def __call__(self, pfad, daten=None, header=None):
    req = urllib.request.Request(
      self.url + '/api/' + pfad,
      data=None if daten is None else json.dumps(daten).encode(),
      headers={'Content-Type': 'application/json', **(header or {})})
    try:
      antwort = self.opener.open(req, timeout=30)
      return antwort.status, json.loads(antwort.read() or b'{}')
    except urllib.error.HTTPError as e:
      text = e.read()
      try:
        return e.code, json.loads(text)
      except ValueError:
        return e.code, {'error': text[:200].decode('utf-8', 'replace')}


def neue_email():
  """Eindeutige Adresse für ein Wegwerf-Konto (Tests laufen beliebig oft)."""
  return f'test-{int(time.time() * 1000)}-{next(_nummer)}@example.ch'


def neues_konto(api):
  """Registriert ein frisches Kundenkonto über die API und ist danach eingeloggt.
  Nur das Registrieren kommt von einer eigenen IP: Ein voller Lauf legt über 50 Konten an und
  stiesse sonst an die Grenze pro IP (REGISTRIERUNG_MAX_PRO_IP in api/konto/register.php)."""
  email = neue_email()
  status, antwort = Api(api.url, fremde_ip(), api.cookies)('konto/register.php', {'name': 'Test Kundin', 'email': email, 'password': PASSWORT})
  assert status == 201, f'Registrieren fehlgeschlagen: {status} {antwort}'
  return email


def js_fehler_sammeln(seite):
  """JavaScript-Fehler der Seite in seite.js_fehler sammeln (Liste, leer = alles gut)."""
  seite.js_fehler = []
  seite.on('pageerror', lambda e: seite.js_fehler.append(str(e)))
  return seite


class Browser:
  """Chrome über Playwright; sammelt JavaScript-Fehler jeder Seite."""

  def __init__(self, playwright, chrome):
    self.browser = playwright.chromium.launch(**({'executable_path': chrome} if chrome else {}))

  def seite(self, url, breite=1280, hoehe=800, warten=True):
    kontext = self.browser.new_context(viewport={'width': breite, 'height': hoehe})
    seite = js_fehler_sammeln(kontext.new_page())
    seite.on('dialog', lambda d: d.accept())  # Rückfragen (confirm) bestätigen
    seite.goto(url)
    if warten:
      seite.wait_for_load_state('networkidle')
    return seite

  def schliessen(self):
    self.browser.close()


def im_browser_registrieren(seite):
  """Neues Konto im Browser anlegen (Cookie liegt dann im Browser), Seite neu laden."""
  email = neue_email()
  seite.evaluate("""([email, pw]) => fetch('api/konto/register.php', {method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name: 'Test Kundin', email, password: pw})})""", [email, PASSWORT])
  seite.reload()
  seite.wait_for_load_state('networkidle')
  return email


def anfragen_verzoegern(seite, teil, ms):
  """Langsames Netz nachstellen: Anfragen, deren Adresse `teil` enthält, kommen ms später an."""
  seite.evaluate("""([teil, ms]) => {
    const original = window.fetch;
    window.fetch = (url, opt) => String(url).includes(teil)
      ? new Promise(r => setTimeout(r, ms)).then(() => original(url, opt))
      : original(url, opt)
  }""", [teil, ms])


def toast_text(seite):
  return seite.text_content('#toast') if seite.is_visible('#toast') else ''
