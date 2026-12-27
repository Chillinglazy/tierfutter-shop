"""Tempo-Tests: sichern gemessene Verbesserungen der API mit grosszügigen Zeitgrenzen,
damit der Test auch auf einem langsamen Rechner nicht wackelt. Ergebnis muss gleich bleiben."""
import json, re, subprocess, tempfile, time
from pathlib import Path
from hilfe import Api, neues_konto
from test_shop import BESTELLDATEN
from test_passwort import PHP, PHP_INI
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


# LÖSCHFRIST LOGIN-PROTOKOLL: Bei jedem Login und einmal pro Besuch löscht privacy_cleanup() alte login_log-Zeilen.
# Ohne Index auf login_at liest die Datenbank dafür jedes Mal die ganze Tabelle (gemessen 300 000 Zeilen ≈ 0,3 s
# pro Login und pro neuem Besuch, und andere Logins warten so lange). Die Tests haben keinen Datenbank-Zugang:
# geprüft wird, dass schema.sql und das Update für bestehende Datenbanken den Index anlegen.
PROJEKT = Path(__file__).resolve().parents[2]


def test_tempo_login_log_hat_index_fuer_loeschfrist(url, browser):
  """login_log hat einen Index auf login_at (schema.sql) und update_login_log_index.sql legt denselben an."""
  schema = (PROJEKT / 'database' / 'schema.sql').read_text(encoding='utf-8')
  tabelle = re.search(r'CREATE TABLE login_log \((.*?)\) ENGINE', schema, re.S).group(1)
  assert re.search(r'KEY idx_login_log_at \(login_at\)', tabelle), 'schema.sql: Index auf login_log.login_at fehlt'
  update = (PROJEKT / 'database' / 'update_login_log_index.sql').read_text(encoding='utf-8')
  assert 'ADD KEY idx_login_log_at (login_at)' in update, 'Update legt den Index nicht an'


# ANMELDE-BREMSE AUFRÄUMEN (includes/anmelde_bremse.php): Das Durchsehen der Zähler-Dateien kostet pro Datei eine
# Abfrage beim Dateisystem (gemessen 20 000 Dateien ≈ 5 s bei jedem neuen Besuch). Es läuft darum höchstens einmal
# pro Minute. Ohne Server: PHP auf der Kommandozeile mit eigenem Temp-Ordner.
BREMSE_DATEIEN = 500  # genug, dass ein unnötiges Durchsehen auffällt; Test bleibt schnell
BREMSE_PHP = """<?php
function json_response(array $d, int $s = 200): never { echo json_encode($d); exit; }
const DB_NAME = 'test'; const DB_PASS = 'test';
require $argv[1];
$ordner = login_bremse_ordner();
$alt = time() - LOGIN_SPERRE_SEKUNDEN - 60;
if ($argv[2] === 'anlegen') {
  for ($i = 0; $i < (int) $argv[3]; $i++) file_put_contents("$ordner/frisch$i", (string) time());
}
if ($argv[2] === 'pause-vorbei') touch("$ordner/" . LOGIN_AUFRAEUMEN_MARKE, $alt);
touch("$ordner/abgelaufen", $alt);
$start = microtime(true);
login_bremse_aufraeumen();
$dauer = microtime(true) - $start;
clearstatcache();
echo json_encode(['dauer' => $dauer, 'abgelaufen_weg' => !is_file("$ordner/abgelaufen"),
  'frische' => count(glob("$ordner/frisch*"))]);
"""


def bremse_aufraeumen(ordner, schritt, anzahl=0):
  """Ein PHP-Lauf: Zähler-Dateien anlegen/Pause beenden, eine abgelaufene Datei dazu, dann aufräumen."""
  befehl = [PHP] + (['-c', PHP_INI] if PHP_INI else []) + [
    '-d', f'sys_temp_dir={ordner}', '-d', 'display_errors=stderr', str(Path(ordner) / 'lauf.php'),
    str(PROJEKT / 'includes' / 'anmelde_bremse.php'), schritt, str(anzahl)]
  lauf = subprocess.run(befehl, capture_output=True, timeout=120)
  assert lauf.returncode == 0, lauf.stderr.decode('utf-8', 'replace')[-500:]
  return json.loads(lauf.stdout)


def test_tempo_bremse_raeumt_hoechstens_einmal_pro_minute_auf(url, browser):
  """Erster Lauf räumt auf (abgelaufene Datei weg, frische bleiben). Gleich danach wird nicht nochmals durch alle
  Dateien gegangen (schnell, abgelaufene bleibt kurz liegen). Ist die Pause vorbei, wird wieder aufgeräumt."""
  if not PHP:
    return
  with tempfile.TemporaryDirectory() as ordner:
    (Path(ordner) / 'lauf.php').write_text(BREMSE_PHP, encoding='utf-8')
    erster = bremse_aufraeumen(ordner, 'anlegen', BREMSE_DATEIEN)
    assert erster['abgelaufen_weg'] and erster['frische'] == BREMSE_DATEIEN, erster
    zweiter = bremse_aufraeumen(ordner, 'gleich-danach')
    assert not zweiter['abgelaufen_weg'], 'Aufräumen lief in der Pause nochmals durch alle Dateien'
    assert zweiter['dauer'] < 0.2, f'Aufräumen in der Pause dauerte {zweiter["dauer"]:.2f} s'
    dritter = bremse_aufraeumen(ordner, 'pause-vorbei')
    assert dritter['abgelaufen_weg'] and dritter['frische'] == BREMSE_DATEIEN, dritter


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
