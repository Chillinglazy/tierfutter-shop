"""Optik-Tests: sichern die Reparaturen des Optik-Prüfers vom 25.12.2026 (lange Texte auf dem Handy).
Messen im echten Browser, ob etwas aus dem Bildschirm ragt oder gequetscht wird."""
from hilfe import WARTE_MS, im_browser_registrieren

HANDY_KLEIN, HANDY = 320, 390
LANGER_NAME = 'Premium Wildlachs & Süsskartoffel Sensitive Senior Hypoallergen Spezialrezeptur'
LANGER_BETREFF = 'Frage zur Lieferung und zur Futterumstellung bei empfindlichem Magen meines Hundes'
ZEILE_MAX_PX = 30     # Link mit 14 px Schrift: eine Zeile ist rund 22 px hoch, zwei rund 45 px
TIPPFLAECHE_MIN_PX = 40
SPIEL_PX = 2          # Rundung beim Messen
LUECKE_MAX_PX = 16    # Name darf höchstens so weit vor dem Löschknopf enden (Rasterabstand 12 px)


def seite_breite(seite):
  return seite.evaluate('document.documentElement.scrollWidth - innerWidth')


def test_handy_plan_mehrere_krankheiten_passt(url, browser):
  """320 px: Plan mit drei Krankheiten darf die Seite nicht breiter machen (war 32 px zu breit:
  Produktspalte und Sprungmarken liefen über den Rand)."""
  seite = browser.seite(url, HANDY_KLEIN, 568)
  seite.check('input[name=planAnimal][value=Hund]', force=True)
  for wert in ('1', '2', '3'):
    seite.check(f'input[name=planCondition][value="{wert}"]', force=True)
  seite.click('#planSubmit')
  seite.wait_for_selector('#planResult:not([hidden])')
  seite.wait_for_timeout(WARTE_MS)
  assert seite_breite(seite) <= SPIEL_PX, f'Seite {seite_breite(seite)} px breiter als 320 px'
  umbruch = seite.eval_on_selector('.plan-jump', 'n => getComputedStyle(n).whiteSpace')
  assert umbruch != 'nowrap', 'Sprungmarken im Plan brechen nicht um (Regel der Kopf-Navigation greift)'


def test_warenkorb_langer_name_nutzt_platz(url, browser):
  """Langer Produktname im Warenkorb reicht bis zum Löschknopf (war auf ~130 px gequetscht)."""
  seite = browser.seite(url, HANDY, 844)
  seite.evaluate("localStorage.setItem('tierfutter-cart', JSON.stringify({1: 99}))")
  seite.reload()
  seite.wait_for_load_state('networkidle')
  seite.click('.cart-btn')
  seite.wait_for_selector('.cart-row')
  luecke = seite.evaluate("""name => {
    const row = document.querySelector('.cart-row'), info = row.querySelector('.cart-info')
    info.querySelector('strong').textContent = name
    return row.querySelector('.cart-remove').getBoundingClientRect().left - info.getBoundingClientRect().right }""", LANGER_NAME)
  assert luecke <= LUECKE_MAX_PX, f'Produktname endet {luecke:.0f} px vor dem Löschknopf'


def test_bestellungen_betrag_bricht_nicht_um(url, browser):
  """Meine Bestellungen auf 320 px: Betrag bleibt bei langem Produktnamen in einer Zeile."""
  seite = browser.seite(url, HANDY_KLEIN, 568)
  im_browser_registrieren(seite)
  seite.evaluate("""() => fetch('api/shop/cart.php', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({action: 'add', product_id: 1, quantity: 1})})""")
  status = seite.evaluate("""() => fetch('api/shop/order.php', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({first_name: 'Test', last_name: 'Kundin', email: 'bestellung@example.ch', phone: '079 123 45 67',
      street: 'Testweg 1', zip: '8225', city: 'Siblingen', payment_method: 'Rechnung', terms: true, privacy: true, account: true})}).then(r => r.status)""")
  assert status in (200, 201), f'Bestellung: {status}'
  seite.click('#accountBtn')
  seite.click('#ordersBtn')
  seite.wait_for_selector('#orders .order-line')
  zeilen = seite.evaluate("""name => {
    const line = document.querySelector('#orders .order-line')
    line.firstElementChild.textContent = '1 × ' + name
    const bereich = document.createRange(); bereich.selectNodeContents(line.lastElementChild)
    return new Set([...bereich.getClientRects()].map(r => Math.round(r.top))).size }""", LANGER_NAME)
  assert zeilen <= 1, f'Betrag bricht auf {zeilen} Zeilen um'


def test_anfrage_langer_betreff_passt(url, browser):
  """Meine Anfragen auf 390 px: langer Betreff mit „Neue Antwort“ quetscht sich nicht, Status-Schild
  bleibt im Dialog. Die Anfrage-Liste wird vorgespielt (kein Eintrag in der DB, Support-Limit 5/Stunde)."""
  seite = browser.seite(url, HANDY, 844)
  im_browser_registrieren(seite)
  anfrage = {'ticket_id': 1, 'subject': LANGER_BETREFF, 'status': 'in Bearbeitung', 'category': 'Sonstiges', 'order_id': None,
             'created_at': '2026-12-25 10:00:00', 'unread': 1, 'messages': []}
  seite.route('**/api/support/tickets.php', lambda r: r.fulfill(json={'tickets': [anfrage]}) if r.request.method == 'GET'
              else r.fulfill(json={'unread': 0}))
  seite.click('#accountBtn')
  seite.click('#ticketsBtn')
  seite.wait_for_selector('#tickets .ticket summary')
  masse = seite.evaluate("""() => {
    const s = document.querySelector('#tickets .ticket summary'), r = s.getBoundingClientRect()
    return {status: s.querySelector('.status').getBoundingClientRect().right - r.right, betreff: s.querySelector('strong').getBoundingClientRect().width} }""")
  assert masse['status'] <= SPIEL_PX, f'Status-Schild ragt {masse["status"]:.0f} px aus der Anfrage'
  assert masse['betreff'] >= 200, f'Betreff nur {masse["betreff"]:.0f} px breit'


def test_handy_fokusrahmen_in_navigation_sichtbar(url, browser):
  """Tab auf die Wisch-Navigation (390 px): der Fokus-Rahmen liegt ganz innerhalb der Leiste
  (die Leiste schneidet alles ab, was über ihren Rand ragt)."""
  seite = browser.seite(url, HANDY, 844)
  seite.focus('header nav a')
  seite.keyboard.press('Shift+Tab')
  seite.keyboard.press('Tab')
  ragt = seite.evaluate("""() => {
    const a = document.activeElement, nav = a.closest('nav'), cs = getComputedStyle(a)
    const aussen = parseFloat(cs.outlineOffset) + parseFloat(cs.outlineWidth)
    const r = a.getBoundingClientRect(), n = nav.getBoundingClientRect()
    return Math.max(n.top - (r.top - aussen), (r.bottom + aussen) - n.bottom, n.left - (r.left - aussen)) }""")
  assert ragt <= 0.5, f'Fokus-Rahmen wird {ragt:.0f} px abgeschnitten'


def test_abmelden_zeigt_gastansicht_mit_fokus(url, browser):
  """Konto-Menü → Abmelden per Tastatur (390 px): Gastansicht ohne Überlauf, Warenkorb leer, und der
  Fokus liegt auf „Anmelden“ (Optik-Prüfer 26.12.2026: fiel auf den Seitenanfang zurück, weil der
  fokussierte Menüknopf verschwindet)."""
  seite = browser.seite(url, HANDY, 844)
  im_browser_registrieren(seite)
  seite.click('.add >> nth=0')
  seite.wait_for_timeout(WARTE_MS)
  seite.click('#accountBtn')
  seite.focus('#logoutBtn')
  seite.keyboard.press('Enter')
  seite.wait_for_selector('#account', state='hidden')
  seite.wait_for_timeout(WARTE_MS)
  assert seite.is_visible('#loginBtn'), 'Knopf „Anmelden“ fehlt nach dem Abmelden'
  assert seite.text_content('#count').strip() == '0', 'Warenkorb-Zähler nach dem Abmelden nicht 0'
  assert seite_breite(seite) <= SPIEL_PX, f'Seite {seite_breite(seite)} px breiter als 390 px'
  fokus = seite.evaluate('document.activeElement.id')
  assert fokus == 'loginBtn', f'Fokus nach dem Abmelden auf „{fokus or "Seitenanfang"}“ statt „Anmelden“'
  assert not seite.js_fehler, seite.js_fehler


def test_passwort_vergessen_fenster_buendig_und_ohne_ueberlauf(url, browser):
  """320 px, Fenster „Passwort vergessen?“ (Optik-Prüfer 26.12.2026): eine lange Meldung mit E-Mail-Adresse
  lief 49 px aus dem Fenster, und „Zurück zum Anmelden“ stand 4 px eingerückt statt bündig mit dem Feld."""
  seite = browser.seite(url, HANDY_KLEIN, 568)
  seite.evaluate("openAuth('login')")
  seite.click('#forgotBtn')
  seite.wait_for_selector('#reset[open]')
  seite.evaluate("""document.getElementById('resetMessage').textContent =
    'Bitte schreib uns an vorname.nachname.mit.sehr.langem.namen@beispiel-tierfutter-shop.ch'""")
  masse = seite.evaluate("""() => {
    const d = document.getElementById('reset')
    return {ueber: d.scrollWidth - d.clientWidth,
      einzug: document.getElementById('resetBack').getBoundingClientRect().left
        - document.getElementById('resetEmail').getBoundingClientRect().left} }""")
  assert masse['ueber'] <= SPIEL_PX, f'Meldung ragt {masse["ueber"]} px aus dem Fenster'
  assert abs(masse['einzug']) <= 0.5, f'„Zurück zum Anmelden“ {masse["einzug"]:.0f} px eingerückt'
  assert not seite.js_fehler, seite.js_fehler


def test_warenkorb_werkzeuge_einzeilig(url, browser):
  """320 px, angemeldet (Optik-Prüfer 27.12.2026): „Neu laden“ und „Warenkorb leeren“ brachen je in zwei
  Zeilen („Neu / laden“). Jeder Knopf muss einzeilig bleiben und im Fenster liegen."""
  seite = browser.seite(url, HANDY_KLEIN, 568)
  im_browser_registrieren(seite)
  seite.click('.add >> nth=0')
  seite.wait_for_timeout(WARTE_MS)
  seite.evaluate('openCart()')
  seite.wait_for_selector('#cartTools:not([hidden]) #cartReload:not([hidden])')
  knoepfe = seite.evaluate("""() => [...document.querySelectorAll('#cartTools .text-btn')].map(b => {
    const text = [...b.childNodes].find(n => n.nodeType === 3 && n.textContent.trim())
    const r = document.createRange(); r.selectNodeContents(text)
    const zeilen = new Set([...r.getClientRects()].filter(q => q.width > 1).map(q => Math.round(q.top))).size
    const d = document.getElementById('cart').getBoundingClientRect(), k = b.getBoundingClientRect()
    return {text: b.innerText.trim(), zeilen, raus: Math.max(k.right - d.right, d.left - k.left)} })""")
  for k in knoepfe:
    assert k['zeilen'] <= 1, f'„{k["text"]}“ bricht auf {k["zeilen"]} Zeilen um'
    assert k['raus'] <= 0, f'„{k["text"]}“ ragt {k["raus"]:.0f} px aus dem Warenkorb'
  assert not seite.js_fehler, seite.js_fehler


def test_handy_quer_fokusrahmen_im_dialog_sichtbar(url, browser):
  """Handy quer 844×390 (Optik-Prüfer 27.12.2026): Tab auf „Zum Support-Formular“ scrollt den niedrigen
  Dialog bis an den Rand, der Fokus-Rahmen war unten abgeschnitten."""
  seite = browser.seite(url, 844, 390)
  seite.route('**/api/konto/passwort.php', lambda r: r.fulfill(status=503, json={'error': 'Der E-Mail-Versand ist gerade nicht möglich.'}))
  seite.evaluate("openAuth('login')")
  seite.click('#forgotBtn')
  seite.fill('#resetEmail', 'kundin@example.ch')
  seite.click('#resetSubmit')
  seite.wait_for_selector('#resetSupport:not([hidden])')
  seite.evaluate("document.getElementById('reset').scrollTop = 0")
  seite.focus('#resetSubmit')
  seite.keyboard.press('Tab')
  ragt = seite.evaluate("""() => {
    const a = document.activeElement, d = a.closest('dialog'), cs = getComputedStyle(a)
    const aussen = parseFloat(cs.outlineOffset) + parseFloat(cs.outlineWidth)
    const r = a.getBoundingClientRect(), q = d.getBoundingClientRect()
    return {id: a.id, ragt: Math.max((r.bottom + aussen) - (q.top + d.clientTop + d.clientHeight), q.top - (r.top - aussen))} }""")
  assert ragt['id'] == 'resetSupport', f'Fokus auf „{ragt["id"]}“ statt „Zum Support-Formular“'
  assert ragt['ragt'] <= 0.5, f'Fokus-Rahmen wird {ragt["ragt"]:.0f} px abgeschnitten'


def test_lange_meldung_bleibt_lesbar(url, browser):
  """Meldung „Anmeldung abgelaufen“ (110 Zeichen) verschwand nach 2,2 s (Optik-Prüfer 27.12.2026):
  nach 3 s muss sie noch zu sehen sein, eine kurze Meldung verschwindet weiter rasch."""
  seite = browser.seite(url, HANDY, 844)
  seite.evaluate('toast(SESSION_EXPIRED)')
  seite.wait_for_timeout(3000)
  assert seite.is_visible('#toast'), 'lange Meldung nach 3 s schon weg'
  seite.evaluate("toast('Im Warenkorb')")
  seite.wait_for_timeout(2600)
  assert not seite.is_visible('#toast'), 'kurze Meldung bleibt zu lange stehen'


def test_packung_huepft_und_warenkorb_stoesst_an(url, browser):
  """Maus auf eine Produktkarte: die Packung hüpft (Quang 27.12.2026). Der Warenkorb-Knopf hat eine eigene
  Bewegung: vorher hiessen beide Keyframes „huepfen“, der Knopf lief darum mit der Packungs-Drehung."""
  seite = browser.seite(url)
  karte = seite.locator('#products .card').first
  karte.scroll_into_view_if_needed()
  seite.wait_for_timeout(WARTE_MS)
  karte.hover()
  namen = seite.evaluate("[...document.querySelectorAll('#products .bag')].flatMap(b => b.getAnimations()).map(a => a.animationName)")
  assert 'huepfen' in namen, f'Packung hüpft nicht beim Überfahren: {namen}'
  seite.evaluate('bumpCart()')
  knopf = seite.evaluate("document.querySelector('.cart-btn').getAnimations().map(a => a.animationName)")
  assert knopf and 'huepfen' not in knopf, f'Warenkorb-Knopf nutzt die Packungs-Bewegung: {knopf}'
  assert not seite.js_fehler, seite.js_fehler


# NEUGESTALTUNG (Optik-Prüfer 27.12.2026)
DESKTOP = 1366
QUER = (844, 390)
KOPF_QUER_MAX_PX = 80   # fester Kopf im Querformat: eine Zeile (vorher 115 px von 390)


def plan_erstellen(seite, krankheiten):
  seite.check('input[name=planAnimal][value=Hund]', force=True)
  for wert in krankheiten:
    seite.check(f'input[name=planCondition][value="{wert}"]', force=True)
  seite.click('#planSubmit')
  seite.wait_for_selector('#planResult:not([hidden])')
  seite.wait_for_timeout(WARTE_MS)


def test_kopf_navigation_bricht_nicht_um(url, browser):
  """Gast mit dreistelliger Warenkorb-Zahl: „Futter finden“ brach in zwei Zeilen (auch bei 1920 px)."""
  seite = browser.seite(url, DESKTOP, 768)
  seite.evaluate("document.getElementById('count').textContent = '107'")
  umgebrochen = seite.evaluate("""() => [...document.querySelectorAll('header nav a')].filter(a => {
    const r = document.createRange(); r.selectNodeContents(a)
    return new Set([...r.getClientRects()].map(x => Math.round(x.top))).size > 1 }).map(a => a.textContent.trim())""")
  assert not umgebrochen, f'Navigation bricht um: {umgebrochen}'


def test_kopf_quer_einzeilig(url, browser):
  """Handy quer (844×390): der feste Kopf darf nicht fast ein Drittel der Höhe belegen."""
  seite = browser.seite(url, *QUER)
  hoehe = seite.evaluate("document.querySelector('.site-head').getBoundingClientRect().height")
  assert hoehe <= KOPF_QUER_MAX_PX, f'Kopf quer {hoehe:.0f} px hoch'
  assert seite_breite(seite) <= SPIEL_PX, 'Seite quer breiter als der Bildschirm'


def test_plan_preise_auf_gleicher_hoehe(url, browser):
  """Plan mit drei Krankheiten: „Passt zu …“ stand unter dem Knopf, die Preise einer Reihe sprangen um 20 px."""
  seite = browser.seite(url, DESKTOP, 900)
  plan_erstellen(seite, ('1', '2', '3'))
  reihen = seite.evaluate("""() => { const r = {}
    for (const c of document.querySelectorAll('#planResult .card'))
      (r[Math.round(c.getBoundingClientRect().top)] ||= []).push(c.querySelector('.price-line').getBoundingClientRect().top)
    return Object.values(r) }""")
  assert reihen, 'keine Plan-Karten'
  for preise in reihen:
    assert max(preise) - min(preise) <= SPIEL_PX, f'Preise einer Reihe auf verschiedener Höhe: {preise}'


def test_produktzeile_ohne_doppeltes_schild(url, browser):
  """Das Schild der Karte („Getreidefrei“) stand noch einmal in der Zeile darunter; Mengen brachen
  auf dem Handy zwischen Zahl und Einheit („6 × 200 / g“)."""
  seite = browser.seite(url, HANDY, 844)
  karten = seite.evaluate("""() => [...document.querySelectorAll('#products .card')].map(c => [
    c.querySelector('.badge')?.textContent.trim() ?? '', c.querySelector('.desc').textContent])""")
  assert karten, 'keine Produktkarten'
  for schild, zeile in karten:
    assert not schild or schild not in zeile.split(', '), f'Schild „{schild}“ doppelt: {zeile}'
    assert not any(ch.isdigit() for ch in zeile) or ' g' not in zeile and ' kg' not in zeile, f'Menge kann umbrechen: {zeile!r}'


def test_plan_schrittzahl_neben_frage(url, browser):
  """320 px: die Zahl „2“ stand allein in einer Zeile, die Frage rutschte darunter."""
  seite = browser.seite(url, HANDY_KLEIN, 568)
  versatz = seite.evaluate("""() => [...document.querySelectorAll('.plan-box legend')].map(l => {
    const zahl = l.querySelector('.step-no').getBoundingClientRect(), r = document.createRange()
    r.setStartAfter(l.querySelector('.step-no')); r.setEndAfter(l.lastChild)
    return Math.round(r.getClientRects()[0].top - zahl.top) })""")
  assert all(abs(v) <= SPIEL_PX * 4 for v in versatz), f'Frage nicht neben der Zahl: {versatz}'


def test_nebenseiten_mit_eigener_schrift(url, browser):
  """404- und Wartungsseite hatten noch die alte Gestaltung (Arial/Georgia in Mint-Kasten)."""
  for seite_name in ('404.html', 'wartung.html'):
    seite = browser.seite(f'{url}/{seite_name}', HANDY, 844)
    seite.evaluate('document.fonts.ready')
    geladen = seite.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)")
    assert 'Inter' in geladen and 'Source Serif 4' in geladen, f'{seite_name}: Schriften {geladen}'


def test_wartungsseite_adresse_einzeilig_und_admin_link_antippbar(url, browser):
  """Die E-Mail-Adresse brach nach dem @ (PC) bzw. im Namen „tierfutter-/shop“ (Handy) um; der
  Fokus-Rahmen des Admin-Links lag auf der Zeile darüber."""
  for breite, hoehe in ((HANDY_KLEIN, 568), (375, 812), (768, 1024), (1440, 900), QUER):
    seite = browser.seite(f'{url}/wartung.html', breite, hoehe)
    seite.evaluate('document.fonts.ready')
    assert seite_breite(seite) <= 0, f'{breite} px: Seite zu breit'
    adresse = seite.locator('a[href^="mailto:"]').bounding_box()
    assert adresse['height'] <= ZEILE_MAX_PX, f'{breite} px: Adresse umgebrochen ({adresse})'
    link = seite.locator('a[href="/admin.html"]')
    assert link.bounding_box()['height'] >= TIPPFLAECHE_MIN_PX, f'{breite} px: Admin-Link zu klein'
    seite.keyboard.press('Tab')  # Tastatur-Modus, sonst kein :focus-visible
    link.focus()
    rahmen = link.evaluate('a => { const s = getComputedStyle(a); return parseFloat(s.outlineOffset) + parseFloat(s.outlineWidth) }')
    assert 0 < rahmen <= SPIEL_PX, f'{breite} px: Fokus-Rahmen {rahmen} px ausserhalb der Tippfläche'


def test_admin_login_meldung_im_bild(url, browser):
  """Handy quer, kleines Handy, 200 % Zoom: Die Meldung „E-Mail oder Passwort falsch“ stand unter dem
  Bildschirmrand, nach dem Absenden sah man nichts. Antwort nachgestellt (zählt nicht in der Anmelde-Bremse)."""
  for breite, hoehe in (QUER, (HANDY_KLEIN, 568), (720, 450)):
    seite = browser.seite(f'{url}/admin.html', breite, hoehe)
    seite.route('**/admin_login.php', lambda r: r.fulfill(
      status=401, content_type='application/json', body='{"error": "Testmeldung"}'))
    seite.fill('#loginEmail', 'test@example.ch')
    seite.fill('#loginPassword', 'falsch-falsch')
    seite.press('#loginPassword', 'Enter')
    seite.wait_for_selector('#loginMessage:has-text("Testmeldung")')
    seite.wait_for_timeout(WARTE_MS)  # die Seite rollt weich
    unten = seite.evaluate("document.getElementById('loginMessage').getBoundingClientRect().bottom - innerHeight")
    assert unten <= SPIEL_PX, f'{breite}×{hoehe}: Meldung {unten:.0f} px unter dem Bildschirmrand'


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
