"""Tempo-Tests: sichern gemessene Verbesserungen der API mit grosszügigen Zeitgrenzen,
damit der Test auch auf einem langsamen Rechner nicht wackelt. Ergebnis muss gleich bleiben."""
import time
from hilfe import Api, neues_konto
from test_shop import BESTELLDATEN

ERFUNDENE_PRODUKTE = 30000  # so viele Produktnummern, die es nicht gibt (früher eine Prozedur pro Nummer: ~1 Min.)
GRENZE_S = 3                # erlaubte Antwortzeit in Sekunden (gemessen nachher: unter 0,2 s)


def erfundene_liste(echte):
  """{product_id: menge} mit vielen erfundenen Nummern und den echten Einträgen am Schluss."""
  return {**{str(100000 + i): 1 for i in range(ERFUNDENE_PRODUKTE)}, **echte}


def gemessen(api, pfad, daten):
  start = time.perf_counter()
  status, antwort = api(pfad, daten)
  return status, antwort, time.perf_counter() - start


def test_tempo_gastbestellung_mit_erfundenen_produkten(url, browser):
  """Gast-Bestellung mit tausenden erfundenen Produktnummern: schnell, nur das echte Produkt wird bestellt."""
  status, antwort, dauer = gemessen(Api(url), 'shop/order.php',
                                    {**BESTELLDATEN, 'items': erfundene_liste({'1': 2})})
  assert status == 201, (status, antwort)
  assert dauer < GRENZE_S, f'Bestellung dauerte {dauer:.1f} s'
  einzelpreis = Api(url)('shop/products.php')[1]['products'][0]['price']
  assert abs(antwort['total'] - 2 * einzelpreis) < 0.001, antwort


def test_tempo_warenkorb_uebernehmen_mit_erfundenen_produkten(url, browser):
  """Gast-Warenkorb übernehmen (merge) mit tausenden erfundenen Nummern: schnell, echte Einträge kommen an."""
  api = Api(url)
  neues_konto(api)
  api('shop/cart.php', {'action': 'add', 'product_id': 2, 'quantity': 98})
  status, antwort, dauer = gemessen(api, 'shop/cart.php',
                                    {'action': 'merge', 'items': erfundene_liste({'1': 2, '2': 5, '3': 150, 'x': 1})})
  assert status == 200, (status, antwort)
  assert dauer < GRENZE_S, f'Übernehmen dauerte {dauer:.1f} s'
  assert antwort['items'] == {'1': 2, '2': 99, '3': 99}, antwort


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
