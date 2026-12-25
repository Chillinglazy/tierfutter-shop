"""Tempo-Tests: sichern gemessene Verbesserungen der API mit grosszügigen Zeitgrenzen,
damit der Test auch auf einem langsamen Rechner nicht wackelt. Ergebnis muss gleich bleiben."""
import time
from hilfe import Api, neues_konto
from test_shop import BESTELLDATEN
from test_sicherheit import MAX_CART_LINES

# Seit der Sicherheitsprüfung nimmt der Server höchstens MAX_CART_LINES Zeilen an (mehr → 422/413).
# Der Test füllt diese Grenze mit Nummern, die es nicht gibt (früher eine Abfrage pro Nummer).
GRENZE_S = 3  # erlaubte Antwortzeit in Sekunden, grosszügig (gemessen: unter 0,1 s)


def erfundene_liste(echte):
  """{product_id: menge}: erfundene Nummern bis zur Zeilen-Grenze, die echten Einträge am Schluss."""
  erfunden = MAX_CART_LINES - len(echte)
  return {**{str(100000 + i): 1 for i in range(erfunden)}, **echte}


def gemessen(api, pfad, daten):
  start = time.perf_counter()
  status, antwort = api(pfad, daten)
  return status, antwort, time.perf_counter() - start


def test_tempo_gastbestellung_mit_erfundenen_produkten(url, browser):
  """Gast-Bestellung mit vielen erfundenen Produktnummern: schnell, nur das echte Produkt wird bestellt."""
  status, antwort, dauer = gemessen(Api(url), 'shop/order.php',
                                    {**BESTELLDATEN, 'items': erfundene_liste({'1': 2})})
  assert status == 201, (status, antwort)
  assert dauer < GRENZE_S, f'Bestellung dauerte {dauer:.1f} s'
  einzelpreis = Api(url)('shop/products.php')[1]['products'][0]['price']
  assert abs(antwort['total'] - 2 * einzelpreis) < 0.001, antwort


def test_tempo_warenkorb_uebernehmen_mit_erfundenen_produkten(url, browser):
  """Gast-Warenkorb übernehmen (merge) mit vielen erfundenen Nummern: schnell, echte Einträge kommen an."""
  api = Api(url)
  neues_konto(api)
  api('shop/cart.php', {'action': 'add', 'product_id': 2, 'quantity': 98})
  status, antwort, dauer = gemessen(api, 'shop/cart.php',
                                    {'action': 'merge', 'items': erfundene_liste({'1': 2, '2': 5, '3': 150, 'x': 1})})
  assert status == 200, (status, antwort)
  assert dauer < GRENZE_S, f'Übernehmen dauerte {dauer:.1f} s'
  assert antwort['items'] == {'1': 2, '2': 99, '3': 99}, antwort


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
