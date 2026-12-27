"""Funktions-Tests: Shop in zwei Fenstern (Tabs) gleichzeitig, Wechsel im Anmelde-Dialog,
Tastatur im Konto-Menü, Ausfälle beim Laden und gelöschte Support-Anfragen."""
from hilfe import Api, PASSWORT, WARTE_MS, im_browser_registrieren, js_fehler_sammeln, neues_konto, toast_text
from test_shop import BESTELLDATEN, bestellformular_ausfuellen


def zweites_fenster(seite):
  """Gleicher Browser (gleiches Cookie, gleicher localStorage), neuer Tab."""
  tab = js_fehler_sammeln(seite.context.new_page())
  tab.goto(seite.url)
  tab.wait_for_load_state('networkidle')
  return tab


def in_den_warenkorb(seite, nummer):
  seite.locator('#products .add').nth(nummer).click()
  seite.wait_for_timeout(WARTE_MS)


def bestellen(seite):
  """Warenkorb öffnen, Bestellformular ausfüllen und absenden."""
  seite.click('.cart-btn')
  seite.click('#orderBtn')
  bestellformular_ausfuellen(seite)
  seite.click('#checkoutSubmit')
  seite.wait_for_timeout(2 * WARTE_MS)


def anzahl_bestellungen(seite):
  return seite.evaluate("fetch('api/shop/orders.php').then(r => r.json()).then(r => r.orders.length)")


# ---------------------------------------------------------------------------

def test_fenster_bestellt_nur_angezeigten_warenkorb(url, browser):
  """Tab B zeigt 1 Produkt, in Tab A kam ein zweites dazu: Tab B darf nicht still beide bestellen."""
  a = browser.seite(url)
  im_browser_registrieren(a)
  in_den_warenkorb(a, 0)
  b = zweites_fenster(a)
  in_den_warenkorb(a, 1)
  bestellen(b)
  assert anzahl_bestellungen(b) == 0, 'Tab B hat mehr bestellt, als er angezeigt hat'
  assert 'anderen Fenster' in b.text_content('#checkoutMessage'), f'keine Erklärung: {b.text_content("#checkoutMessage")!r}'
  assert b.text_content('#count') == '2', 'Tab B zeigt den aktuellen Warenkorb nicht'
  b.click('#checkoutSubmit')  # jetzt stimmt die Anzeige: Bestellung geht durch
  b.wait_for_selector('#checkoutDone:not([hidden])')
  assert not a.js_fehler + b.js_fehler, a.js_fehler + b.js_fehler


def test_fenster_nach_bestellung_im_anderen_kein_endlos_fehler(url, browser):
  """Tab B hat schon bestellt; Tab A zeigt noch den alten Warenkorb: Erklärung und aktueller (leerer) Stand."""
  a = browser.seite(url)
  im_browser_registrieren(a)
  in_den_warenkorb(a, 0)
  b = zweites_fenster(a)
  bestellen(b)
  b.wait_for_selector('#checkoutDone:not([hidden])')
  bestellen(a)
  assert 'anderen Fenster' in a.text_content('#checkoutMessage'), f'Meldung: {a.text_content("#checkoutMessage")!r}'
  assert a.text_content('#count') == '0', 'Tab A zeigt weiter den alten Warenkorb (Sackgasse)'


def test_fenster_gast_ansicht_bestellt_nicht_kontowarenkorb(url, browser):
  """Server-Seite: Browser zeigt Gast-Warenkorb (account false), Session ist aber angemeldet und der
  Konto-Warenkorb ist ein anderer → 409 statt Bestellung des Konto-Warenkorbs."""
  api = Api(url)
  neues_konto(api)
  api('shop/cart.php', {'action': 'add', 'product_id': 5})
  status, antwort = api('shop/order.php', {**BESTELLDATEN, 'items': {'3': 2}})
  assert status == 409, f'erwartet 409, bekommen {status} {antwort}'
  assert 'angemeldet' in antwort.get('error', '')
  assert api('shop/orders.php')[1]['orders'] == [], 'trotzdem bestellt'


def test_fenster_anmeldung_im_anderen_wird_uebernommen(url, browser):
  """Tab A meldet sich an: Tab B (noch als Gast angezeigt) zeigt danach auch das Konto."""
  a = browser.seite(url)
  in_den_warenkorb(a, 0)
  b = zweites_fenster(a)
  a.click('#loginBtn')
  a.click('#authSwitch')
  a.fill('#name', 'Test Kundin')
  a.fill('#email', f'test-fenster-{id(a)}-{a.evaluate("Date.now()")}@example.ch')
  a.fill('#password', 'geheim123')
  a.click('#authSubmit')
  a.wait_for_selector('#account:not([hidden])')
  b.wait_for_timeout(2 * WARTE_MS)
  assert b.is_visible('#account'), 'Tab B zeigt weiter "Gast" – bestellt sonst unbemerkt mit dem Konto'
  assert b.text_content('#count') == '1', f'Tab B Warenkorb: {b.text_content("#count")}'


def test_fenster_gast_warenkorb_geht_nicht_verloren(url, browser):
  """Gast legt in Tab A und Tab B je ein Produkt ab: nach Neu laden sind beide da."""
  a = browser.seite(url)
  b = zweites_fenster(a)
  in_den_warenkorb(a, 0)
  in_den_warenkorb(b, 1)
  a.reload()
  a.wait_for_load_state('networkidle')
  assert a.text_content('#count') == '2', f'Produkt aus dem anderen Tab verloren: {a.text_content("#count")}'


def test_kaputter_gast_warenkorb_zaehlt_richtig(url, browser):
  """localStorage von Hand verändert (Text/negative Menge): nur gültige Einträge zählen, kein Absturz."""
  seite = browser.seite(url)
  seite.evaluate("localStorage.setItem('tierfutter-cart', JSON.stringify({1: 2, 2: 'x', 3: -1, 4: 1.5}))")
  seite.reload()
  seite.wait_for_load_state('networkidle')
  assert seite.text_content('#count') == '2', f'Anzahl im Header: {seite.text_content("#count")!r}'
  assert not seite.js_fehler, seite.js_fehler


def test_anmelden_registrieren_wechsel_behaelt_eingaben(url, browser):
  """E-Mail eingetippt, dann 'Registrieren' gewählt: Eingabe bleibt stehen."""
  seite = browser.seite(url)
  seite.click('#loginBtn')
  seite.fill('#email', 'kundin@example.ch')
  seite.fill('#password', 'geheim123')
  seite.click('#authSwitch')
  assert seite.input_value('#email') == 'kundin@example.ch', 'E-Mail beim Wechsel gelöscht'
  assert seite.input_value('#password') == 'geheim123', 'Passwort beim Wechsel gelöscht'


def test_konto_menue_schliesst_beim_wegtabben(url, browser):
  """Tastatur: Konto-Menü öffnen, mit Tab hinaus → Menü schliesst sich."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.focus('#accountBtn')
  seite.keyboard.press('Enter')
  anzahl = seite.locator('#accountMenu [role=menuitem]:not([hidden])').count()
  for _ in range(anzahl + 1):
    seite.keyboard.press('Tab')
  ausserhalb = seite.evaluate("!document.activeElement.closest('#account')")
  assert ausserhalb, 'Fokus ist noch im Menü'
  assert seite.evaluate("document.getElementById('accountMenu').hidden"), 'Menü bleibt offen, obwohl der Fokus weg ist'


def test_plan_krankheiten_nachladen(url, browser):
  """Liste der Krankheiten kam nicht: Meldung erklärt es, 'Plan anzeigen' lädt sie nochmals."""
  seite = browser.seite(url)
  seite.evaluate("""() => {
    const original = window.fetch;
    window.fetch = (u, o) => String(u).includes('diet_plan') ? Promise.reject(new Error('weg')) : original(u, o);
    return loadConditions().then(() => window.fetch = original)
  }""")
  assert 'nochmals' in seite.text_content('#planConditions'), seite.text_content('#planConditions')
  seite.check('input[name=planAnimal][value=Hund]', force=True)
  seite.click('#planSubmit')
  seite.wait_for_timeout(WARTE_MS)
  assert seite.locator('input[name=planCondition]').count() > 0, 'Krankheiten nicht nachgeladen'
  assert 'auswählen' in seite.text_content('#planMessage')


def test_antwort_auf_geloeschte_anfrage_zeigt_liste(url, browser):
  """Kunde antwortet auf eine inzwischen gelöschte Anfrage: Meldung und aktuelle Liste."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.evaluate("openTickets()")
  seite.wait_for_timeout(WARTE_MS)
  # So sieht die Liste aus, wenn der Support die Anfrage inzwischen gelöscht hat
  seite.evaluate("""document.getElementById('ticketsList').innerHTML = `<details class="order ticket" open>
    <summary>Nr. 999999</summary><form class="ticket-reply" data-ticket="999999">
    <textarea required>Hallo</textarea><button class="btn solid" type="submit">Nachricht senden</button></form></details>`""")
  seite.click('#ticketsList .ticket-reply button')
  seite.wait_for_timeout(WARTE_MS)
  assert 'nicht' in toast_text(seite), toast_text(seite)
  assert seite.locator('[data-ticket="999999"]').count() == 0, 'gelöschte Anfrage bleibt stehen'


def test_antwort_abgelaufen_anmelden_behaelt_text(url, browser):
  """Kunde schreibt in „Meine Support-Anfragen“ eine Antwort, die Anmeldung läuft ab: Anmeldefenster
  direkt darüber, der Text bleibt im Feld (früher: Fenster schliessen, oben anmelden, Text weg)."""
  seite = browser.seite(url)
  email = im_browser_registrieren(seite)
  seite.evaluate("openTickets()")
  seite.wait_for_timeout(WARTE_MS)
  seite.evaluate("""document.getElementById('ticketsList').innerHTML = `<details class="order ticket" open>
    <summary>Nr. 999999</summary><form class="ticket-reply" data-ticket="999999">
    <textarea required></textarea><button class="btn solid" type="submit">Nachricht senden</button></form></details>`""")
  seite.fill('#ticketsList textarea', 'Meine Antwort')
  seite.context.clear_cookies()
  seite.click('#ticketsList .ticket-reply button')
  seite.wait_for_selector('#auth[open]', timeout=3000)
  assert seite.input_value('#email') == email, 'E-Mail des Kontos nicht vorausgefüllt'
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_selector('#auth', state='hidden')
  assert seite.input_value('#ticketsList textarea') == 'Meine Antwort', 'Antwort-Text ist weg'
  assert seite.is_enabled('#ticketsList .ticket-reply button'), 'Senden-Knopf bleibt gesperrt'


def test_registrieren_mit_vorhandener_email_zeigt_passwort_vergessen(url, browser):
  """Wer sich mit einer schon registrierten E-Mail nochmals registriert, hat meist das Passwort vergessen.
  Früher stand nur „bereits registriert“; „Passwort vergessen?“ gab es erst nach dem Wechsel zu „Anmelden“."""
  email = neues_konto(Api(url))
  seite = browser.seite(url)
  seite.click('#registerBtn')
  seite.fill('#name', 'Test Kundin')
  seite.fill('#email', email)
  seite.fill('#password', 'irgendwas123')
  seite.click('#authSubmit')
  seite.wait_for_timeout(WARTE_MS)
  assert 'bereits registriert' in seite.text_content('#authMessage')
  assert seite.is_visible('#forgotBtn'), '„Passwort vergessen?“ fehlt bei schon registrierter E-Mail'
  seite.click('#forgotBtn')
  assert seite.input_value('#resetEmail') == email, 'E-Mail nicht übernommen'


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
