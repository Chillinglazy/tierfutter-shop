"""Lade-Tests: Startseite im Browser (Anzahl Anfragen, Startfoto passend zur Bildschirmgrösse,
Session parallel zu den Produkten). Grenzen grosszügig, damit langsame Rechner nicht rot werden."""
from hilfe import WARTE_MS, im_browser_registrieren

MAX_START_ANFRAGEN = 14        # heute 10 (HTML, CSS, JS, 2 Bilder, Favicon, 4 API-Aufrufe)
MAX_START_KB = 300             # heute ca. 150 KB ungepackt (der Server packt live noch)
PRODUKTE_VERZOEGERT_MS = 1200  # so lange hängen die Produkte im Test (langsames Netz)


def anfragen_beim_start(browser, url, breite, hoehe, dpr=1, handy=False):
  """Startseite laden und alle Anfragen als (Adresse ohne Server, Bytes) zurückgeben."""
  kontext = browser.browser.new_context(viewport={'width': breite, 'height': hoehe},
                                        device_scale_factor=dpr, is_mobile=handy, has_touch=handy)
  seite = kontext.new_page()
  liste = []
  seite.on('requestfinished', lambda r: liste.append((r.url[len(url):].lstrip('/'), r.sizes()['responseBodySize'])))
  seite.goto(url)
  seite.wait_for_load_state('networkidle')
  seite.wait_for_timeout(300)
  kontext.close()
  return liste


def fotos(liste):
  return [a for a, _ in liste if 'hero-foto' in a]


def test_startfoto_nur_wo_sichtbar(url, browser):
  """Handy (bis 600 px, Foto ausgeblendet): kein Startfoto laden. Sonst genau eines in passender Grösse."""
  assert fotos(anfragen_beim_start(browser, url, 390, 844, 3, True)) == [], 'Handy lädt das ausgeblendete Startfoto'
  assert fotos(anfragen_beim_start(browser, url, 600, 900, 2, True)) == [], '600 px lädt das ausgeblendete Startfoto'
  assert fotos(anfragen_beim_start(browser, url, 1280, 800)) == ['assets/hero-foto-420.webp']
  assert fotos(anfragen_beim_start(browser, url, 1280, 800, 2)) == ['assets/hero-foto-840.webp']
  # Rahmen ist höchstens 420 px breit: auch Tablet/kleines Fenster braucht kein 840er-Bild
  assert fotos(anfragen_beim_start(browser, url, 1000, 800)) == ['assets/hero-foto-420.webp'], 'zu grosses Foto'
  assert fotos(anfragen_beim_start(browser, url, 800, 1000)) == ['assets/hero-foto-420.webp'], 'zu grosses Foto'


def test_start_anfragen_begrenzt(url, browser):
  """Startseite: wenige Anfragen, kein API-Aufruf doppelt, Gesamtgrösse begrenzt."""
  liste = anfragen_beim_start(browser, url, 1280, 800)
  api = [a.split('?')[0] for a, _ in liste if a.startswith('api/')]
  assert len(api) == len(set(api)), f'API doppelt aufgerufen: {api}'
  assert len(liste) <= MAX_START_ANFRAGEN, f'{len(liste)} Anfragen beim Start: {[a for a, _ in liste]}'
  kb = sum(b for _, b in liste) / 1024
  assert kb <= MAX_START_KB, f'Start lädt {kb:.0f} KB'


def test_session_parallel_zu_produkten(url, browser):
  """Angemeldet: session.php startet, ohne auf products.php zu warten; Konto und Warenkorb erscheinen trotzdem."""
  seite = browser.seite(url)
  im_browser_registrieren(seite)
  seite.add_init_script("""(() => {
    window.__ablauf = [];
    const original = window.fetch;
    window.fetch = (adresse, opt) => {
      const name = String(adresse).split('/').pop().split('?')[0];
      __ablauf.push('start ' + name);
      const warten = name === 'products.php' ? new Promise(r => setTimeout(r, %d)) : Promise.resolve();
      return warten.then(() => original(adresse, opt)).then(r => { __ablauf.push('ende ' + name); return r })
    }
  })()""" % PRODUKTE_VERZOEGERT_MS)
  seite.reload()
  seite.wait_for_selector('#account:not([hidden])', timeout=PRODUKTE_VERZOEGERT_MS + 5000)
  seite.wait_for_timeout(WARTE_MS)
  ablauf = seite.evaluate('__ablauf')
  assert ablauf.index('start session.php') < ablauf.index('ende products.php'), f'Session wartet auf Produkte: {ablauf}'
  assert ablauf.index('start cart.php') > ablauf.index('ende products.php'), f'Warenkorb vor den Produkten: {ablauf}'
  seite.locator('#products .add').first.click()
  seite.wait_for_timeout(WARTE_MS)
  assert seite.text_content('#count') == '1', 'Warenkorb nach dem Anmelden falsch'
  assert not seite.js_fehler, seite.js_fehler


def test_tippen_baut_karten_nur_bei_neuer_auswahl(url, browser):
  """Gewicht tippen: Bleibt die Auswahl gleich (z. B. '1' → '12' → '12.5'), werden die Karten nicht neu
  gebaut (sonst ruckelt das Tippen auf schwachen Handys und die Karten blenden bei jeder Taste neu ein).
  Ändert sich die Auswahl, stimmen Karten und Anzahl."""
  seite = browser.seite(url)
  seite.evaluate("""() => { window.__neu = 0; new MutationObserver(l => { window.__neu += l.length })
    .observe(document.getElementById('products'), { childList: true }) }""")
  gleich = seite.evaluate("""() => { const passt = w => products.filter(p => w >= p.weight_min && w <= p.weight_max).map(p => p.product_id).join();
    return passt(1) === passt(12) && passt(12) === passt(12.5) && passt(12.5) === products.map(p => p.product_id).join() }""")
  seite.click('#weight')
  seite.keyboard.type('12.5')
  seite.wait_for_timeout(300)
  if gleich:  # Test-DB: Gewicht 1, 12 und 12.5 passt zu allen Produkten
    assert seite.evaluate('__neu') == 0, f"Karten {seite.evaluate('__neu')}-mal neu gebaut, obwohl die Auswahl gleich blieb"
  erwartet = seite.evaluate('products.filter(p => 12.5 >= p.weight_min && 12.5 <= p.weight_max).length')
  assert seite.locator('#products .card').count() == erwartet
  # Auswahl ändert sich: Karten und Anzahl passen sich an
  seite.fill('#weight', '50')
  seite.wait_for_timeout(300)
  erwartet = seite.evaluate('products.filter(p => 50 >= p.weight_min && 50 <= p.weight_max).map(p => String(p.product_id))')
  ids = seite.eval_on_selector_all('#products .card', 'els => els.map(e => e.dataset.productId)')
  assert ids == erwartet, f'falsche Karten nach Gewicht 50: {ids}'
  assert seite.text_content('#resultCount') == f'{len(erwartet)} Produkte'
  # unmögliche Eingabe: leere Liste mit passender Erklärung, danach wieder alles
  seite.fill('#weight', '-5')
  seite.wait_for_timeout(300)
  assert 'Gewicht über 0 kg' in seite.text_content('#products .empty')
  seite.fill('#weight', '')
  seite.wait_for_timeout(300)
  assert seite.locator('#products .card').count() == seite.evaluate('products.length')
  assert not seite.js_fehler, seite.js_fehler


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
