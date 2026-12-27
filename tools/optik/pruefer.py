"""Optik-Prüfer für den Tierfutter-Shop.

Klickt sich wie ein Mensch durch index.html und admin.html, in 6 Fenstergrössen,
als Gast, eingeloggt und als Admin. Misst optische Fehler, macht Fotos und
Übersichtsblätter. Anleitung: docs/optik-pruefer.md

Aufruf:  python3 tools/optik/pruefer.py --url http://127.0.0.1:8080 [--voll]
Testkonto (nur Test-DB!): Umgebungsvariablen OPTIK_EMAIL / OPTIK_PASSWORT,
das Konto braucht role = 'admin'.
"""
import argparse, json, os, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

HIER = Path(__file__).resolve().parent
GROESSEN = {
  'handy-klein': (320, 568), 'handy': (390, 844), 'handy-gross': (430, 932),
  'tablet': (820, 1180), 'quer-klein': (960, 540), 'desktop': (1366, 768),
  # 25.12.2026 (Optik-Prüfer): Handy quer und die üblichen Bruchstellen 768/1024/1280/1920 dazu
  'handy-quer': (844, 390), 'tablet-hoch': (768, 1024), 'laptop-klein': (1024, 768),
  'laptop': (1280, 800), 'gross': (1920, 1080),
}
# Statische Seiten (nur als Gast): Rechtstexte und die Fehler-/Wartungsseiten
STATISCH = ['agb.html', 'datenschutz.html', '404.html', 'wartung.html']
# GEFÄHRLICHE KNÖPFE: nie anklicken (verändern Daten oder melden ab)
GEFAEHRLICH = re.compile(r'lösch|loesch|abmeld|logout|bestell.*abschick|kaufen|ausführen|speichern|erstellen|hinzufügen', re.I)

KLICKBAR_JS = r"""() => {
  const els = [...document.querySelectorAll('a, button, [role=button], [onclick], .tile, label.tile')]
  const out = []
  els.forEach((el, i) => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el)
    if (!r.width || !r.height || cs.visibility === 'hidden' || el.closest('[hidden]') || el.closest('dialog:not([open])')) return
    if (el.type === 'submit' || el.classList.contains('danger')) return
    const href = el.getAttribute('href') || ''
    if (href.startsWith('http') || href.startsWith('mailto') || href.startsWith('tel')) return
    out.push({i, text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 40), sig: el.tagName + '.' + el.className + '|' + (el.getAttribute('onclick') || href).replace(/\d+/g, '#')})
  })
  return out
}"""

MESSEN_JS = r"""() => {
  const W = innerWidth, fehler = []
  // sichtbar = hat Grösse und liegt nicht ganz ausserhalb eines Scroll-/Clip-Bereichs
  const geclippt = el => { const r = el.getBoundingClientRect()
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const cs = getComputedStyle(p); if (cs.overflowX === 'visible' && cs.overflowY === 'visible') continue
      const q = p.getBoundingClientRect()
      if (r.bottom <= q.top || r.top >= q.bottom || r.right <= q.left || r.left >= q.right) return true }
    return false }
  const sichtbar = el => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el)
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && !el.closest('dialog:not([open])') && !geclippt(el) }
  // Kasten des eigentlichen Textes (nicht der ganzen Block-Box)
  const textBox = el => { const rg = document.createRange(); rg.selectNodeContents(el); return rg.getBoundingClientRect() }
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '')
  const text = el => (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40)
  if (document.documentElement.scrollWidth > W + 1) fehler.push({art: 'Überlauf', wo: 'Seite', info: 'Seite breiter als Fenster: ' + document.documentElement.scrollWidth + ' > ' + W})
  // Offener Dialog (showModal) liegt absichtlich über der Seite: dann nur ihn prüfen
  const modal = [...document.querySelectorAll('dialog[open]')].pop()
  const alle = [...(modal || document.body).querySelectorAll('*')].filter(sichtbar)
  for (const el of alle) {
    const cs = getComputedStyle(el), r = el.getBoundingClientRect()
    const scrollt = /(auto|scroll)/.test(cs.overflowX)
    let inScroll = false
    for (let p = el.parentElement; p; p = p.parentElement) if (/(auto|scroll)/.test(getComputedStyle(p).overflowX)) { inScroll = true; break }
    if (!scrollt && cs.overflowX === 'hidden' && el.scrollWidth > el.clientWidth + 1 && text(el))
      fehler.push({art: 'Abgeschnitten', wo: name(el), info: text(el)})
    if (cs.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1)
      fehler.push({art: 'Abgeschnitten', wo: name(el), info: '… ' + text(el)})
    if (!inScroll && (r.right > W + 1 || r.left < -1) && cs.position !== 'fixed' && el.children.length === 0 && text(el))
      fehler.push({art: 'Ausserhalb', wo: name(el), info: text(el) + ' (' + Math.round(r.left) + '–' + Math.round(r.right) + ' px)'})
    if (el.children.length === 0 && text(el) && parseFloat(cs.fontSize) < 9)
      fehler.push({art: 'Zu klein', wo: name(el), info: cs.fontSize})
  }
  // Wort getrennt: Wort aus einem Textknoten über zwei Zeilen
  const blaetter = alle.filter(el => el.children.length === 0 && text(el))
  for (const el of blaetter) {
    const tn = [...el.childNodes].find(n => n.nodeType === 3 && n.textContent.trim()); if (!tn) continue
    const re = /\S{6,}/g; let m
    while ((m = re.exec(tn.textContent))) {
      const rg = document.createRange(); rg.setStart(tn, m.index); rg.setEnd(tn, m.index + m[0].length)
      const zeilen = new Set([...rg.getClientRects()].map(q => Math.round(q.top)))
      // Umbruch nach Bindestrich, @ oder Punkt ist normal, nur echte Trennung mitten im Wort zählt
      const teile = [...rg.getClientRects()]
      const ende1 = teile.length > 1 ? m[0].slice(0, Math.round(m[0].length * teile[0].width / teile.reduce((s, q) => s + q.width, 0))) : ''
      if (zeilen.size > 1 && !/[-@.\/]\S?$/.test(ende1)) { fehler.push({art: 'Wort getrennt', wo: name(el), info: m[0]}); break }
    }
  }
  // Überlappt: zwei Text-Blätter > 25 % übereinander
  for (let a = 0; a < blaetter.length; a++) for (let b = a + 1; b < blaetter.length; b++) {
    const A = blaetter[a], B = blaetter[b]
    if (A.contains(B) || B.contains(A)) continue
    const p = textBox(A), q = textBox(B)
    const x = Math.max(0, Math.min(p.right, q.right) - Math.max(p.left, q.left)), y = Math.max(0, Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top))
    const klein = Math.min(p.width * p.height, q.width * q.height)
    if (klein && x * y / klein > 0.25) fehler.push({art: 'Überlappt', wo: name(A) + ' / ' + name(B), info: text(A) + ' / ' + text(B)})
  }
  // Verdeckt: schwebender Kasten (absolute) mit Text liegt über einem Bild (z. B. Schriftzug im Logo)
  const imgs = [...document.images].filter(sichtbar)
  for (const el of alle) {
    if (getComputedStyle(el).position !== 'absolute' || !text(el)) continue
    const p = el.getBoundingClientRect()
    for (const img of imgs) {
      if (el.contains(img)) continue
      const q = img.getBoundingClientRect()
      const x = Math.max(0, Math.min(p.right, q.right) - Math.max(p.left, q.left)), y = Math.max(0, Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top))
      if (x * y > 0.03 * q.width * q.height) fehler.push({art: 'Verdeckt', wo: name(el) + ' über ' + (img.alt || img.src).slice(0, 30), info: text(el)})
    }
  }
  for (const img of document.images) if (img.complete && img.naturalWidth === 0 && sichtbar(img)) fehler.push({art: 'Fehler', wo: 'Bild', info: img.src})
  return fehler
}"""


def bekannt():
  f = HIER / 'bekannt.txt'
  if not f.exists(): return []
  return [z.split('#')[0].strip() for z in f.read_text(encoding='utf-8').splitlines() if z.split('#')[0].strip()]


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('--url', default='http://127.0.0.1:8080')
  ap.add_argument('--voll', action='store_true', help='jeden Knopf anklicken (sonst gleiche Knöpfe nur einmal)')
  ap.add_argument('--groessen', default=','.join(GROESSEN))
  ap.add_argument('--chrome', default=os.environ.get('OPTIK_CHROME', ''))
  ap.add_argument('--aus', default=str(HIER / 'ausgabe'))
  a = ap.parse_args()
  aus = Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
  email, pw = os.environ.get('OPTIK_EMAIL'), os.environ.get('OPTIK_PASSWORT')
  ausnahmen = bekannt()
  befunde, fotos = [], []

  with sync_playwright() as p:
    br = p.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
    zustaende = [('gast', 'index.html'), ('kunde', 'index.html'), ('admin', 'admin.html')] + [('gast', s) for s in STATISCH]
    for zustand, seite in zustaende:
      if zustand != 'gast' and not email: continue
      for gname in a.groessen.split(','):
        w, h = GROESSEN[gname]
        # reduced_motion: keine Scroll-/Einblend-Animationen während der Prüfung (sonst Zufallsbefunde „Nicht klickbar“)
        ctx = br.new_context(viewport={'width': w, 'height': h}, locale='de-CH', reduced_motion='reduce')
        pg = ctx.new_page()
        # Links mit target=_blank (z. B. „Datenschutz“ im Support-Formular) öffnen ein neues Fenster; offen gelassen
        # rückt es die geprüfte Seite in den Hintergrund (Browser bremst sie), spätere Klicks liefen dann in die
        # 2-s-Grenze (Zufallsbefund „Nicht klickbar“ bei AGB/Admin, 27.12.2026). Die Seiten selbst prüft STATISCH.
        ctx.on('page', lambda neu: neu.close())
        konsole = []
        pg.on('console', lambda m: m.type == 'error' and konsole.append(m.text))
        pg.on('pageerror', lambda e: konsole.append(str(e)))
        pg.on('response', lambda r: r.status >= 400 and konsole.append(f'{r.status} {r.url}'))
        url = f'{a.url}/{seite}'

        def vorbereiten():
          pg.goto(url); pg.wait_for_load_state('networkidle')
          if zustand == 'admin' and pg.locator('#loginEmail').is_visible():
            pg.fill('#loginEmail', email); pg.fill('#loginPassword', pw)
            pg.press('#loginPassword', 'Enter'); pg.wait_for_timeout(800)
          if zustand == 'admin':
            erste = pg.locator('#tableList a, #tableList button, nav a').first
            if erste.count(): erste.click(); pg.wait_for_timeout(500)

        pg.goto(url); pg.wait_for_load_state('networkidle')
        if zustand == 'kunde':
          pg.evaluate("([e,p]) => fetch('api/konto/login.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:e,password:p})})", [email, pw])
          pg.reload(); pg.wait_for_load_state('networkidle')
        if zustand == 'admin':
          pg.fill('#loginEmail', email); pg.fill('#loginPassword', pw)
          pg.press('#loginPassword', 'Enter'); pg.wait_for_timeout(800)
          # erste Tabelle öffnen, damit die Tabellenansicht geprüft wird
          erste = pg.locator('#tableList a, #tableList button, nav a').first
          if erste.count(): erste.click(); pg.wait_for_timeout(500)

        def pruefen(schritt):
          pg.wait_for_timeout(400)
          for f in pg.evaluate(MESSEN_JS) + [{'art': 'Fehler', 'wo': 'Konsole', 'info': k} for k in konsole]:
            zeile = f"{f['art']} | {seite} | {f['wo']} | {f['info']}"
            if any(x in zeile for x in ausnahmen): continue
            befunde.append({**f, 'seite': seite, 'zustand': zustand, 'groesse': gname, 'schritt': schritt})
          konsole.clear()
          datei = aus / f"{zustand}-{seite.split('.')[0]}-{gname}-{len(fotos):03d}.png"
          pg.screenshot(path=str(datei), full_page=False)
          fotos.append((datei, f'{zustand} {seite.split(".")[0]} {gname}: {schritt}'))

        pruefen('Start')
        start_url = pg.url
        gesehen = set()
        for k in pg.evaluate(KLICKBAR_JS):
          if GEFAEHRLICH.search(k['text']) or (not a.voll and k['sig'] in gesehen): continue
          gesehen.add(k['sig'])
          el = pg.locator('a, button, [role=button], [onclick], .tile, label.tile').nth(k['i'])
          try:
            try:
              el.scroll_into_view_if_needed(timeout=2000); el.click(timeout=2000)
            except Exception:
              # Ansicht hat sich durch frühere Klicks verändert: Startzustand neu laden, über den Text suchen
              vorbereiten()
              pg.get_by_text(k['text'], exact=True).first.click(timeout=2000)
          except Exception as e:
            # 25.12.2026: auch „Nicht klickbar“ gegen bekannt.txt prüfen (Sprunglink wurde sonst immer gemeldet)
            if any(x in f"Nicht klickbar | {seite} | {k['sig'][:60]} | {k['text']}" for x in ausnahmen): continue
            befunde.append({'art': 'Nicht klickbar', 'wo': k['sig'][:60], 'info': k['text'], 'seite': seite, 'zustand': zustand, 'groesse': gname, 'schritt': k['text']})
            continue
          pruefen('Klick: ' + (k['text'] or k['sig'][:30]))
          # zurück: offene Dialoge schliessen, sonst neu laden
          if pg.url != start_url: pg.goto(start_url); pg.wait_for_load_state('networkidle')
          pg.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
        ctx.close()
    br.close()

  # Übersichtsblätter: 6 Fotos pro Zeile
  try:
    from PIL import Image, ImageDraw
    for start in range(0, len(fotos), 48):
      teil = fotos[start:start + 48]
      bilder = [Image.open(f).convert('RGB') for f, _ in teil]
      for b in bilder: b.thumbnail((260, 420))
      sp, zh = 6, 450
      blatt = Image.new('RGB', (sp * 270, ((len(bilder) + sp - 1) // sp) * zh), 'white')
      d = ImageDraw.Draw(blatt)
      for n, (b, (_, titel)) in enumerate(zip(bilder, teil)):
        x, y = (n % sp) * 270, (n // sp) * zh
        blatt.paste(b, (x + 5, y + 22)); d.text((x + 5, y + 4), titel[:44], fill='black')
      blatt.save(aus / f'uebersicht-{start // 48 + 1}.png')
  except ImportError:
    pass

  # Bericht: gleiche Fehler zusammenfassen
  gruppen = {}
  for b in befunde:
    key = (b['art'], b['seite'], b['wo'], b['info'])
    gruppen.setdefault(key, []).append(f"{b['zustand']}/{b['groesse']} ({b['schritt']})")
  zeilen = [f'{len(gruppen)} verschiedene Befunde ({len(befunde)} insgesamt), {len(fotos)} Fotos']
  for (art, seite, wo, info), wo_ueberall in sorted(gruppen.items()):
    zeilen.append(f'{art} | {seite} | {wo} | {info} | in: {", ".join(sorted(set(wo_ueberall)))}')
  (aus / 'bericht.txt').write_text('\n'.join(zeilen) + '\n', encoding='utf-8')
  print('\n'.join(zeilen))
  sys.exit(1 if gruppen else 0)


if __name__ == '__main__':
  main()
