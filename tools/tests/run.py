"""Funktions-Tests des Tierfutter-Shops: spielen den Shop wie ein Mensch mit Fehlern durch
(abgelaufene Anmeldung, Doppelklicks, langsames Netz, Datenbank weg, Höchstmengen …).

NUR GEGEN EINE TEST-DATENBANK laufen lassen, nie gegen die echte Website: Die Tests legen
Wegwerf-Konten (test-…@example.ch), Bestellungen, Pläne und Support-Anfragen an.

So startet man sie (Ablauf wie in CLAUDE.md, „Running and checking“):
  1. Test-DB mit schema.sql + procedures.sql aufsetzen, Kopie der Website mit eigener
     includes/config.local.php darauf zeigen lassen, `php -S 127.0.0.1:8101 -t <kopie>` starten
     (zweite Kopie mit DB_PROCEDURES = false auf Port 8102).
  2. Ein Konto registrieren und in der Test-DB zum Admin machen:
     UPDATE users SET role = 'admin' WHERE email = 'admin@example.ch';
  3. TEST_ADMIN_EMAIL=admin@example.ch TEST_ADMIN_PASSWORT=… \
       python tools/tests/run.py --url http://127.0.0.1:8101 [--url http://127.0.0.1:8102] [--nur plan]
     Chrome: --chrome "C:/Program Files/Google/Chrome/Application/chrome.exe" (oder Umgebungsvariable TEST_CHROME).
Ohne Admin-Konto werden die Admin-Tests übersprungen. Exit-Code 0 = alles grün.
Sicherheits-Tests für .htaccess (Sperren, Kopfzeilen, Wartungs-Vorschau) laufen nur mit
TEST_APACHE_URL=http://127.0.0.1:<port> (Apache-Kopie auf derselben Test-DB, siehe test_sicherheit.py).
Leerlauf-Abmeldung nur mit TEST_LEERLAUF_URL=http://127.0.0.1:<port> (Kopie auf derselben Test-DB mit
define('SESSION_IDLE_SECONDS', 3) in ihrer config.local.php).
„Passwort vergessen“ nur mit TEST_MAIL_DIR=<ordner> (alle Testkopien mit const MAIL_TEST_DIR = '<ordner>';
in ihrer config.local.php, siehe test_passwort.py).
Hinweis: Support erlaubt Gästen 5 neue Anfragen pro Stunde und IP (Angemeldeten 5 pro Konto); nach mehreren
Läufen Test-DB neu aufsetzen. Tests für Grenzen pro IP und die Wegwerf-Konten (neues_konto) senden von einer
eigenen Adresse 127.x.x.x (fremde_ip()).
"""
import argparse, os, sys, time, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright  # noqa: E402
import test_admin, test_datenschutz, test_fenster, test_laden, test_optik, test_passwort, test_shop, test_sicherheit, test_tempo  # noqa: E402
from hilfe import Browser  # noqa: E402


def main():
  ap = argparse.ArgumentParser(description='Funktions-Tests Tierfutter-Shop')
  ap.add_argument('--url', action='append', required=True, help='Adresse des Testservers (mehrfach möglich)')
  ap.add_argument('--chrome', default=os.environ.get('TEST_CHROME', ''))
  ap.add_argument('--nur', default='', help='nur Tests, deren Name diesen Text enthält')
  a = ap.parse_args()

  tests = (list(test_shop.TESTS) + list(test_fenster.TESTS) + list(test_optik.TESTS) + list(test_tempo.TESTS)
           + list(test_laden.TESTS) + list(test_sicherheit.TESTS) + list(test_passwort.TESTS))
  if test_admin.ADMIN_EMAIL and test_admin.ADMIN_PASSWORT:
    tests += list(test_admin.TESTS) + list(test_datenschutz.TESTS)
  else:
    print('Admin-Tests übersprungen (TEST_ADMIN_EMAIL / TEST_ADMIN_PASSWORT fehlen)')
  tests = [t for t in tests if a.nur in t.__name__]

  rot = []
  with sync_playwright() as p:
    for url in a.url:
      url = url.rstrip('/')
      print(f'\n== {url}')
      for test in tests:
        browser = Browser(p, a.chrome)
        start = time.time()
        try:
          test(url, browser)
          print(f'  grün  {test.__name__} ({time.time() - start:.1f} s)')
        except Exception as e:  # noqa: BLE001 – jeder Fehler ist ein roter Test
          rot.append((url, test.__name__))
          print(f'  ROT   {test.__name__}: {e}')
          if not isinstance(e, AssertionError):
            traceback.print_exc()
        finally:
          browser.schliessen()
  print(f'\n{len(tests) * len(a.url) - len(rot)} grün, {len(rot)} rot')
  sys.exit(1 if rot else 0)


if __name__ == '__main__':
  main()
