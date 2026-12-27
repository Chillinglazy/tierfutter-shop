"""Funktions-Tests für den Shop (index.html und die Kunden-API).
Jeder Test spielt eine Situation durch, in der ein Mensch früher allein gelassen wurde."""
import io
from PIL import Image
from hilfe import (Api, PASSWORT, WARTE_MS, anfragen_verzoegern, im_browser_registrieren,
                   neue_email, neues_konto, toast_text)

BESTELLDATEN = {
  'first_name': 'Test', 'last_name': 'Kundin', 'email': 'bestellung@example.ch', 'phone': '079 123 45 67',
  'street': 'Testweg 1', 'zip': '8225', 'city': 'Siblingen', 'payment_method': 'Rechnung',
  'terms': True, 'privacy': True, 'items': {'1': 1},
}
MAX_FARBABWEICHUNG = 12  # erlaubte Farbabweichung (0–255); verdeckt liegt dort das weisse Formular
FORMULAR = {'#coFirst': 'Test', '#coLast': 'Kundin', '#coEmail': 'bestellung@example.ch',
            '#coPhone': '079 123 45 67', '#coStreet': 'Testweg 1', '#coZip': '8225', '#coCity': 'Siblingen'}


def bestellformular_ausfuellen(seite):
  for feld, wert in FORMULAR.items():
    seite.fill(feld, wert)
  seite.check('#coTerms')
  seite.check('#coPrivacy')


def gespeicherte_plaene(seite):
  return seite.evaluate("fetch('api/ernaehrungsplan/saved_plans.php').then(r => r.json()).then(r => r.plans.length)")


def plan_anzeigen(seite):
  """Katze + erste Krankheit wählen und Plan erstellen."""
  seite.check('input[name=planAnimal][value=Katze]', force=True)
  seite.locator('input[name=planCondition]').first.check(force=True)
  seite.click('#planSubmit')
  seite.wait_for_selector('#planSave')


# ---------------------------------------------------------------------------

def test_anmeldung_abgelaufen_zeigt_anmelden(url, browser):
  """Session weg (lange Pause): Klick auf 'In den Warenkorb' → Hinweis und Knopf 'Anmelden' statt Sackgasse."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  assert seite.is_visible('#account'), 'Konto-Knopf fehlt nach dem Registrieren'
  seite.context.clear_cookies()  # so sieht es aus, wenn der Server die Session gelöscht hat
  seite.locator('#products .add').first.click()
  seite.wait_for_timeout(WARTE_MS)
  assert seite.is_visible('#loginBtn'), 'Knopf "Anmelden" fehlt: Kunde kann sich nicht wieder anmelden'
  assert 'abgelaufen' in toast_text(seite), f'keine verständliche Meldung, Toast: {toast_text(seite)!r}'


def test_bestellung_abgelaufen_nicht_als_gast(url, browser):
  """Bestellung mit abgelaufener Session darf nicht still als Gastbestellung gespeichert werden."""
  status, antwort = Api(url)('shop/order.php', {**BESTELLDATEN, 'account': True})
  assert status == 401, f'erwartet 401, bekommen {status} {antwort}'
  assert 'abgelaufen' in antwort.get('error', '')


def test_support_abgelaufen_nicht_als_gast(url, browser):
  """Support-Anfrage mit abgelaufener Session: Hinweis statt Anfrage ohne Konto."""
  status, antwort = Api(url)('support/tickets.php', {
    'action': 'create', 'name': 'Test', 'email': 'a@example.ch', 'category': 'Konto',
    'subject': 'Abgelaufen', 'message': 'Test', 'website': '', 'account': True})
  assert status == 401, f'erwartet 401, bekommen {status} {antwort}'


def test_leere_support_nachricht_sagt_was_fehlt(url, browser):
  """Nur Leerzeichen als Nachricht: Meldung soll 'eingeben' sagen, nicht 'höchstens 2000 Zeichen'."""
  status, antwort = Api(url)('support/tickets.php', {
    'action': 'create', 'name': 'Test', 'email': 'a@example.ch', 'category': 'Konto',
    'subject': 'Leer', 'message': '   ', 'website': ''})
  assert status == 422 and antwort['error'] == 'Bitte eine Nachricht eingeben.', antwort


def test_hoechstmenge_meldet_sich(url, browser):
  """Bei 99 Stück: '+' und 'In den Warenkorb' sagen, warum nichts passiert (Gast und angemeldet)."""
  for angemeldet in (False, True):
    seite = browser.seite(url)
    if angemeldet:
      im_browser_registrieren(seite)
      seite.evaluate("cartRequest({action: 'add', product_id: 1, quantity: 99})")
      seite.wait_for_timeout(WARTE_MS)
    else:
      seite.evaluate("basket = {1: 99}; save()")
    seite.click('.cart-btn')
    seite.click('#cartItems button[aria-label="Menge erhöhen"]')
    seite.wait_for_timeout(300)
    wer = 'angemeldet' if angemeldet else 'Gast'
    assert '99 Stück' in toast_text(seite), f'{wer}: "+" bei 99 ohne Rückmeldung'
    assert seite.input_value('#cartItems .qty-input') == '99', f'{wer}: Menge hat sich verändert'
    seite.keyboard.press('Escape')
    seite.evaluate("document.getElementById('toast').style.display = 'none'")
    seite.locator('#products [data-product-id="1"] .add').click()
    seite.wait_for_timeout(300)
    assert '99 Stück' in toast_text(seite), f'{wer}: "In den Warenkorb" bei 99 meldet fälschlich "liegt im Warenkorb"'


def test_meldung_ueber_offenem_dialog(url, browser):
  """Meldungen (Toast) müssen über einem offenen Dialog liegen. Auf dem Handy füllt das Bestellformular
  den Bildschirm und verdeckte die Meldung ganz. Geprüft wird die sichtbare Farbe am Rand der Meldung."""
  seite = browser.seite(url, 390, 700)
  seite.locator('#products .add').first.click()
  seite.click('.cart-btn')
  seite.click('#orderBtn')
  seite.evaluate("toast('Probe')")
  seite.wait_for_timeout(400)  # Einblend-Animation abwarten
  box = seite.locator('#toast').bounding_box()
  soll = seite.evaluate("getComputedStyle(document.getElementById('toast')).backgroundColor")
  soll = [int(x) for x in soll[soll.index('(') + 1:soll.index(')')].split(',')[:3]]
  bild = Image.open(io.BytesIO(seite.screenshot(clip={'x': box['x'] + 4, 'y': box['y'] + box['height'] / 2, 'width': 1, 'height': 1})))
  ist = list(bild.convert('RGB').getpixel((0, 0)))
  abweichung = max(abs(a - b) for a, b in zip(soll, ist))
  assert abweichung <= MAX_FARBABWEICHUNG, f'Meldung verdeckt: Farbe {ist} statt {soll}'


def test_plan_wird_nach_anmelden_gespeichert(url, browser):
  """'Anmelden und Plan speichern' → nach dem Anmelden ist der Plan wirklich gespeichert."""
  seite = browser.seite(url)
  plan_anzeigen(seite)
  assert seite.text_content('#planSave') == 'Anmelden und Plan speichern'
  email = neues_konto(Api(url))  # Konto existiert schon, Anmelden geht im Dialog
  seite.click('#planSave')
  seite.fill('#email', email)
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_timeout(2 * WARTE_MS)
  assert gespeicherte_plaene(seite) == 1, 'Plan wurde nach dem Anmelden nicht gespeichert'


def test_plan_doppelklick_speichert_einmal(url, browser):
  """Doppelklick auf 'Plan speichern' legt nur einen Plan an."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  plan_anzeigen(seite)
  anfragen_verzoegern(seite, 'saved_plans.php', 400)
  seite.dblclick('#planSave')
  seite.wait_for_timeout(2 * WARTE_MS)
  assert gespeicherte_plaene(seite) == 1, 'Doppelklick hat den Plan zweimal gespeichert'


def test_bestaetigung_trotz_geschlossenem_dialog(url, browser):
  """Bestelldialog während des Sendens geschlossen: Danach erscheint die Bestätigung trotzdem."""
  seite = browser.seite(url)
  seite.locator('#products .add').first.click()
  seite.click('.cart-btn')
  seite.click('#orderBtn')
  bestellformular_ausfuellen(seite)
  anfragen_verzoegern(seite, 'order.php', 1200)
  seite.click('#checkoutSubmit')
  seite.keyboard.press('Escape')
  assert not seite.evaluate('checkout.open'), 'Dialog liess sich nicht schliessen'
  seite.wait_for_timeout(1200 + 2 * WARTE_MS)
  assert seite.evaluate('checkout.open') and seite.is_visible('#checkoutDone'), 'Bestellung ging ohne Bestätigung durch'
  assert 'Bestellung Nr.' in seite.text_content('#checkoutDoneText')


def test_neue_bestellung_im_supportformular(url, browser):
  """Nach einer Bestellung (angemeldet) lässt sie sich im Support-Formular gleich auswählen."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  assert not seite.is_visible('#spOrder'), 'neues Konto sollte noch keine Bestellung haben'
  seite.locator('#products .add').first.click()
  seite.wait_for_timeout(WARTE_MS)
  seite.click('.cart-btn')
  seite.click('#orderBtn')
  bestellformular_ausfuellen(seite)
  seite.click('#checkoutSubmit')
  seite.wait_for_selector('#checkoutDone:not([hidden])')
  seite.wait_for_timeout(WARTE_MS)
  assert seite.locator('#spOrder option').count() == 2, 'neue Bestellung fehlt im Support-Formular'


def test_warenkorb_ohne_produkte_nicht_leer(url, browser):
  """Produkte laden nicht (Datenbank weg): Warenkorb sagt das, statt 'noch leer'."""
  seite = browser.seite(url)
  seite.evaluate("localStorage.setItem('tierfutter-cart', JSON.stringify({1: 2}))")
  seite.route('**/api/shop/products.php', lambda r: r.fulfill(status=500, content_type='application/json',
                                                              body='{"error":"Serverfehler. Bitte später erneut versuchen."}'))
  seite.reload()
  seite.wait_for_load_state('networkidle')
  assert 'nicht geladen' in seite.text_content('#products')
  seite.click('.cart-btn')
  text = seite.text_content('#cartItems')
  assert 'noch leer' not in text and 'gespeichert' in text, f'Warenkorb behauptet leer: {text!r}'


def test_warenkorb_neu_laden_nach_login_fehler(url, browser):
  """Warenkorb kommt beim Anmelden nicht (Datenbank kurz weg): Hinweis statt 'leer',
  'Neu laden' im Warenkorb holt ihn samt Gast-Warenkorb nach."""
  seite = browser.seite(url)
  email = neue_email()
  Api(url)('konto/register.php', {'name': 'Test Kundin', 'email': email, 'password': PASSWORT})
  seite.evaluate("localStorage.setItem('tierfutter-cart', JSON.stringify({1: 2}))")
  seite.reload()
  seite.wait_for_load_state('networkidle')
  fehler = lambda r: r.fulfill(status=503, content_type='application/json', body='{"error":"Wartung"}')
  seite.route('**/api/shop/cart.php', fehler)
  seite.click('#loginBtn')
  seite.fill('#email', email)
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_timeout(WARTE_MS)
  assert seite.is_visible('#account'), 'Anmeldung ging verloren'
  assert not seite.is_visible('#auth'), 'Anmelde-Fenster bleibt offen, obwohl die Anmeldung geklappt hat'
  assert 'Neu laden' in toast_text(seite), f'kein Hinweis, Toast: {toast_text(seite)!r}'
  seite.click('.cart-btn')
  text = seite.text_content('#cartItems')
  assert 'noch leer' not in text and 'nicht geladen' in text, f'Warenkorb behauptet leer: {text!r}'
  assert not seite.is_visible('#orderBtn'), 'Bestellen trotz fehlendem Warenkorb möglich'
  seite.unroute('**/api/shop/cart.php', fehler)
  seite.click('#cartReload')
  seite.wait_for_timeout(WARTE_MS)
  assert seite.text_content('#count') == '2', f'Gast-Warenkorb nicht übernommen, Zähler {seite.text_content("#count")!r}'
  assert seite.is_visible('#orderBtn'), 'Bestellen fehlt nach dem Neuladen'
  assert not seite.js_fehler, seite.js_fehler


def menge_eintippen(seite, wert):
  feld = seite.locator('#cartItems .qty-input').first
  feld.fill(wert)
  feld.press('Enter')
  seite.wait_for_timeout(WARTE_MS)
  return seite.locator('#cartItems .qty-input').first


def test_menge_eintippen(url, browser):
  """Menge im Warenkorb eintippen statt 50-mal klicken – als Gast und mit Konto; Unsinn und Grenzen."""
  for mit_konto in (False, True):
    seite = browser.seite(url)
    if mit_konto:
      im_browser_registrieren(seite)
    seite.locator('#products .add').first.click()
    seite.wait_for_timeout(WARTE_MS)
    seite.click('.cart-btn')
    feld = menge_eintippen(seite, '12')
    assert feld.input_value() == '12' and seite.text_content('#count') == '12', 'eingetippte Menge nicht übernommen'
    if mit_konto:
      seite.reload()
      seite.wait_for_load_state('networkidle')
      assert seite.text_content('#count') == '12', 'Menge nicht im Konto gespeichert'
      seite.click('.cart-btn')
    feld = menge_eintippen(seite, '150')
    assert feld.input_value() == '99', f'über 99 nicht begrenzt: {feld.input_value()}'
    assert 'Mehr als 99' in toast_text(seite)
    feld = menge_eintippen(seite, '')
    assert feld.input_value() == '99', 'leeres Feld hat die Menge verändert'
    assert 'ganze Zahl' in toast_text(seite), f'keine Erklärung bei leerem Feld: {toast_text(seite)!r}'
    menge_eintippen(seite, '0')
    assert 'noch leer' in seite.text_content('#cartItems'), '0 entfernt das Produkt nicht'
    assert seite.text_content('#count') == '0'
    assert not seite.js_fehler, seite.js_fehler


def test_warenkorb_leeren_fragt_nach(url, browser):
  """'Warenkorb leeren' fragt zuerst nach; Abbrechen lässt alles, Ja leert (Gast und Konto)."""
  for mit_konto in (False, True):
    seite = browser.seite(url)
    if mit_konto:
      im_browser_registrieren(seite)
    for karte in range(2):
      seite.locator('#products .add').nth(karte).click()
      seite.wait_for_timeout(WARTE_MS)
    seite.click('.cart-btn')
    assert not seite.is_visible('#cartReload') if not mit_konto else seite.is_visible('#cartReload'), '"Neu laden" falsch sichtbar'
    seite.click('#cartClear')
    assert seite.is_visible('#cartConfirm'), 'keine Rückfrage vor dem Leeren'
    seite.click('#cartClearNo')
    assert not seite.is_visible('#cartConfirm') and seite.text_content('#count') == '2', 'Abbrechen hat etwas verändert'
    seite.click('#cartClear')
    seite.click('#cartClearYes')
    seite.wait_for_timeout(WARTE_MS)
    assert 'noch leer' in seite.text_content('#cartItems') and seite.text_content('#count') == '0', 'nicht geleert'
    assert not seite.is_visible('#cartClear'), '"Warenkorb leeren" bei leerem Warenkorb sichtbar'
    seite.reload()
    seite.wait_for_load_state('networkidle')
    assert seite.text_content('#count') == '0', 'nach dem Neuladen ist wieder etwas drin'
    assert not seite.js_fehler, seite.js_fehler


def test_warenkorb_api_set_und_clear(url, browser):
  """API: Menge setzen nur 1–99, nur für eigene Positionen; leeren leert nur den eigenen Warenkorb."""
  api = Api(url)
  neues_konto(api)
  api('shop/cart.php', {'action': 'add', 'product_id': 1})
  status, antwort = api('shop/cart.php', {'action': 'set', 'product_id': 1, 'quantity': 7})
  assert status == 200 and antwort['items'] == {'1': 7}, (status, antwort)
  for falsch in (0, 100, -3, 'abc', 2.5, None):
    status, antwort = api('shop/cart.php', {'action': 'set', 'product_id': 1, 'quantity': falsch})
    assert status == 422, f'Menge {falsch!r}: {status} {antwort}'
  status, antwort = api('shop/cart.php', {'action': 'set', 'product_id': 2, 'quantity': 5})
  assert status == 200 and antwort['items'] == {'1': 7}, f'set legt fremde Position an: {antwort}'
  andere = Api(url)
  neues_konto(andere)
  andere('shop/cart.php', {'action': 'add', 'product_id': 3})
  status, antwort = api('shop/cart.php', {'action': 'clear'})
  assert status == 200 and antwort['items'] in ({}, []), (status, antwort)
  assert andere('shop/cart.php')[1]['items'] == {'3': 1}, 'Leeren hat einen fremden Warenkorb getroffen'


def test_kategorie_kacheln_filtern(url, browser):
  """Kacheln 'Für Hunde' / 'Für Katzen' / 'Diätfutter': Anzahl stimmt, Klick filtert und setzt andere Filter zurück."""
  seite = browser.seite(url)
  produkte = Api(url)('shop/products.php')[1]['products']
  seite.select_option('#taste', index=1)  # alter Filter, der zurückgesetzt werden muss
  for nr, (feld, wert) in enumerate((('animal', 'Hund'), ('animal', 'Katze'), ('special', 'Diät'))):
    erwartet = sum(p[feld] == wert for p in produkte)
    kachel = seite.locator('.cat').nth(nr)
    assert kachel.locator('.cat-count').text_content().startswith(f'{erwartet} Produkt'), kachel.text_content()
    kachel.click()
    seite.wait_for_timeout(300)
    assert seite.input_value('#taste') == '', 'alter Filter bleibt nach Klick auf die Kachel stehen'
    assert seite.locator('#products .card').count() == erwartet, f'{wert}: falsche Anzahl Karten'
  assert seite.locator('#products .badge.is-diet').count() == erwartet, 'Diät-Karten ohne Diät-Schild'
  assert not seite.js_fehler, seite.js_fehler


def test_unmoegliches_gewicht_erklaert(url, browser):
  """Gewicht -5 im Filter: Hinweis auf die Zahl statt 'kein Beispielprodukt'."""
  seite = browser.seite(url)
  seite.fill('#weight', '-5')
  assert 'Gewicht über 0' in seite.text_content('#products')
  seite.fill('#weight', '')
  seite.fill('#age', '-1')
  assert 'Alter ab 0' in seite.text_content('#products')


def test_keine_js_fehler_bei_rundgang(url, browser):
  """Rundgang als Gast und angemeldet auf Handy-Breite: keine JavaScript-Fehler."""
  seite = browser.seite(url, 390, 844)
  seite.locator('#products .add').first.click()
  seite.click('.cart-btn')
  seite.keyboard.press('Escape')
  plan_anzeigen(seite)
  im_browser_registrieren(seite)
  for knopf in ('#ordersBtn', '#plansBtn', '#ticketsBtn'):
    seite.click('#accountBtn')
    seite.click(knopf)
    seite.wait_for_timeout(WARTE_MS)
    seite.keyboard.press('Escape')
  assert not seite.js_fehler, seite.js_fehler


def test_plan_mehrere_krankheiten_produkte_einmal(url, browser):
  """Plan mit zwei Krankheiten: jedes Produkt nur einmal, mit "Passt zu" (gleiche Liste wie vom Server),
  gleiche Überschriften in einer Karte; gespeicherter Plan öffnet wieder dieselbe Auswahl."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.check('input[name=planAnimal][value=Hund]')
  seite.check('input[name=planCondition][value="1"]')
  seite.check('input[name=planCondition][value="2"]')
  seite.click('#planSubmit')
  seite.wait_for_selector('#planResult:not([hidden])')
  plan = Api(url)('ernaehrungsplan/diet_plan.php?condition_ids=1,2&animal=Hund')[1]['plan']
  erwartet = list(dict.fromkeys(i for c in plan['conditions'] for i in c['product_ids']))
  karten = seite.eval_on_selector_all('#planResult .card', 'k => k.map(c => +c.dataset.productId)')
  assert karten == erwartet, f'Produkte im Plan {karten}, erwartet {erwartet}'
  for c in plan['conditions']:
    labels = seite.eval_on_selector_all(f'#plan-c{c["condition_id"]} .plan-step strong', 'k => k.map(e => e.textContent)')
    assert labels == list(dict.fromkeys(s['label'] for s in c['steps'])), f'Schritt-Karten {labels}'
  assert seite.locator('#planResult .fits').count() == len(erwartet), '"Passt zu" fehlt'
  seite.fill('#planPet', "Bello's \"Hund\"")
  seite.click('#planSubmit')
  seite.wait_for_timeout(WARTE_MS)
  seite.click('#planSave')
  seite.wait_for_timeout(WARTE_MS)
  seite.evaluate("document.querySelectorAll('input[name=planCondition]').forEach(c => c.checked = false)")
  seite.click('#accountBtn')
  seite.click('#plansBtn')
  seite.wait_for_timeout(WARTE_MS)
  seite.click('#plansList .btn.solid')
  seite.wait_for_timeout(WARTE_MS)
  gewaehlt = seite.eval_on_selector_all('input[name=planCondition]:checked', 'k => k.map(c => +c.value)')
  assert gewaehlt == [1, 2], f'gespeicherter Plan öffnet mit {gewaehlt}'
  assert seite.input_value('#planPet') == "Bello's \"Hund\"", 'Tiername mit Anführungszeichen verändert'
  assert not seite.js_fehler, seite.js_fehler


# ANMELDUNG MITTEN IM AUSFÜLLEN ABGELAUFEN (Leerlauf, Passwort in einem anderen Browser geändert).
# clear_cookies() stellt nach, dass der Server die Sitzung beendet hat.

def wieder_anmelden(seite, email):
  """Das Anmeldefenster muss von selbst über dem Formular stehen, E-Mail vorausgefüllt, mit Erklärung."""
  seite.wait_for_selector('#auth[open]', timeout=3000)
  assert seite.input_value('#email') == email, 'E-Mail des Kontos nicht vorausgefüllt'
  assert 'abgelaufen' in seite.text_content('#authMessage'), 'Anmeldefenster sagt nicht, was los ist'
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_selector('#auth', state='hidden')
  seite.wait_for_timeout(WARTE_MS)


def test_bestellen_abgelaufen_anmelden_behaelt_adresse(url, browser):
  """Kunde füllt die Kasse aus, die Anmeldung läuft ab: Früher blieb nur die Meldung, man musste die Kasse
  schliessen, sich oben anmelden und die Adresse neu eintippen. Jetzt: Anmelden direkt darüber, Adresse bleibt."""
  seite = browser.seite(url)
  email = im_browser_registrieren(seite)
  seite.locator('#products .add').first.click()
  seite.wait_for_timeout(WARTE_MS)
  seite.click('.cart-btn')
  seite.click('#orderBtn')
  total = seite.text_content('#checkoutTotal')
  bestellformular_ausfuellen(seite)
  seite.context.clear_cookies()
  seite.click('#checkoutSubmit')
  wieder_anmelden(seite, email)
  assert seite.evaluate("document.getElementById('checkout').open"), 'Kasse wurde geschlossen'
  assert seite.input_value('#coStreet') == FORMULAR['#coStreet'], 'Adresse ist weg'
  assert seite.text_content('#checkoutTotal') == total, 'Total stimmt nach dem Anmelden nicht'
  seite.click('#checkoutSubmit')
  seite.wait_for_selector('#checkoutDone:not([hidden])', timeout=3000)
  assert not seite.js_fehler, seite.js_fehler


def test_plan_speichern_abgelaufen_speichert_nach_anmelden(url, browser):
  """'Plan speichern' mit abgelaufener Anmeldung: gleich anmelden, danach ist der Plan gespeichert."""
  seite = browser.seite(url)
  email = im_browser_registrieren(seite)
  plan_anzeigen(seite)
  seite.context.clear_cookies()
  seite.click('#planSave')
  wieder_anmelden(seite, email)
  assert gespeicherte_plaene(seite) == 1, 'Plan wurde nach dem erneuten Anmelden nicht gespeichert'


def test_plan_speichern_umweg_passwort_vergessen(url, browser):
  """Gast: 'Anmelden und Plan speichern' → 'Passwort vergessen?' → 'Zurück zum Anmelden' → anmelden.
  Früher ging der Auftrag beim Umweg verloren: angemeldet, aber kein Plan gespeichert."""
  seite = browser.seite(url)
  plan_anzeigen(seite)
  email = neues_konto(Api(url))
  seite.click('#planSave')
  seite.fill('#email', email)
  seite.click('#forgotBtn')
  seite.click('#resetBack')
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_timeout(2 * WARTE_MS)
  assert gespeicherte_plaene(seite) == 1, 'Plan nach dem Umweg über "Passwort vergessen" nicht gespeichert'


def test_plan_speichern_abbrechen_speichert_spaeter_nicht(url, browser):
  """Gegenprobe: Anmeldefenster und 'Passwort vergessen' geschlossen → späteres Anmelden speichert nichts."""
  seite = browser.seite(url)
  plan_anzeigen(seite)
  email = neues_konto(Api(url))
  seite.click('#planSave')
  seite.click('#forgotBtn')
  seite.keyboard.press('Escape')
  seite.click('#loginBtn')
  seite.fill('#email', email)
  seite.fill('#password', PASSWORT)
  seite.click('#authSubmit')
  seite.wait_for_timeout(2 * WARTE_MS)
  assert gespeicherte_plaene(seite) == 0, 'Plan gespeichert, obwohl der Kunde abgebrochen hatte'


def test_support_abgelaufen_behaelt_nachricht(url, browser):
  """Support-Anfrage mit abgelaufener Anmeldung: anmelden direkt darüber, Text bleibt, Hinweis zum Nochmals-Senden."""
  seite = browser.seite(url)
  email = im_browser_registrieren(seite)
  seite.select_option('#spCategory', 'Konto')
  seite.fill('#spSubject', 'Abgelaufen im Formular')
  seite.fill('#spMessage', 'Meine lange Nachricht')
  seite.context.clear_cookies()
  seite.click('#supportSubmit')
  wieder_anmelden(seite, email)
  assert seite.input_value('#spMessage') == 'Meine lange Nachricht', 'Nachricht ist weg'
  assert seite.input_value('#spEmail') == email, 'E-Mail des Kontos fehlt nach dem Anmelden'
  # Nicht nochmals wirklich senden: Support erlaubt nur 5 neue Anfragen pro Stunde und IP (ganze Sammlung)
  assert 'nochmals' in seite.text_content('#supportMessage'), seite.text_content('#supportMessage')


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
