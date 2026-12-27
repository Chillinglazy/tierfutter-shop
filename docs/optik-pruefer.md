# Optik-Prüfer – Tierfutter-Shop

Werkzeug: `tools/optik/pruefer.py` (Python + Playwright). Agent-Beschreibung: `.claude/agents/optik-pruefer.md`.

## Was er macht
- Öffnet `index.html` als **Gast** und **eingeloggt**, `admin.html` als **Admin** und als Gast `agb.html`, `datenschutz.html`, `404.html`, `wartung.html`.
- 11 Grössen: 320×568, 390×844, 430×932, 844×390 (Handy quer), 768×1024, 820×1180, 960×540, 1024×768, 1280×800, 1366×768, 1920×1080 (`--groessen handy,desktop` = Auswahl). Sprache: nur Deutsch.
- Klickt jeden sichtbaren Link/Knopf einmal an (gleiche Knöpfe, z. B. 21× „In den Warenkorb“, nur einmal; `--voll` = alle).
  Nie angeklickt: Absende-Knöpfe (`type=submit`), rote Knöpfe (`.danger`), Löschen/Abmelden/Speichern/Erstellen.
- Misst: Überlauf, Abgeschnitten, Wort getrennt, Ausserhalb, Überlappt (Textflächen), Verdeckt (schwebender Kasten über einem Bild), Zu klein (< 9 px), Fehler (Konsole, HTTP ≥ 400, kaputte Bilder).
- Ergebnis in `tools/optik/ausgabe/` (nicht in git): `bericht.txt`, Fotos, `uebersicht-N.png` (Übersichtsblätter zum Ansehen).
- Gewollte Befunde stehen mit Grund in `tools/optik/bekannt.txt`.
- Läuft mit „Bewegung reduzieren“ (`reduced_motion='reduce'`): Scroll- und Einblend-Animationen würden sonst Zufallsbefunde „Nicht klickbar“ erzeugen. „Nicht klickbar“ für „Zum Inhalt springen“ ist gewollt (Link erscheint erst mit Tab).

## So startet man ihn (im Claude-Cloud-Rechner)
```bash
# 1. Test-Datenbank (nie die echte!)
mariadb-install-db --user=root --datadir=/tmp/optik/data
mariadbd --user=root --datadir=/tmp/optik/data --socket=/tmp/optik/my.sock --pid-file=/tmp/optik/db.pid --port=3306 &
mariadb -uroot -S /tmp/optik/my.sock < database/schema.sql
mariadb -uroot -S /tmp/optik/my.sock < database/procedures.sql
#    Benutzer shop/test anlegen; Kopie des Projekts mit includes/config.local.php auf 127.0.0.1 / shop / test
# 2. Testserver
php -S 127.0.0.1:8080 -t <kopie> &
# 3. Testkonto registrieren (api/konto/register.php), in der Test-DB role='admin' setzen
# 4. Lauf (Chrome: /usr/bin/google-chrome, weil der Playwright-Download gesperrt ist)
OPTIK_CHROME=/usr/bin/google-chrome OPTIK_EMAIL=<testkonto> OPTIK_PASSWORT=<testpasswort> \
  python3 tools/optik/pruefer.py --url http://127.0.0.1:8080
```
Dauer: ca. 20 Minuten, rund 650 Fotos. Exit-Code 0 = keine Befunde.

## Erster Lauf 11.12.2026
3 echte Fehler gefunden und repariert (Vorher/Nachher-Bild im Projekt-Chat):
1. AGB/Datenschutz auf 320 px: Titel „Geschäftsbedingungen“ breiter als der Bildschirm → `.legal h1` mit `clamp()` und Silbentrennung.
2. Admin „Neue Tabelle“ auf dem Handy: Spaltenname/Datentyp abgeschnitten („Bitte w“) → `.create-col label { flex: 1 1 140px }`.
3. Startseite: Sprechblase verdeckte den Schriftzug „TIERFUTTER“ im Logo → Blase unter dem Bild (`.hero-art { padding-bottom: 72px }`).
Danach 0 Befunde.

## Nicht automatisch prüfbar
- Die Live-Seite bei alwaysdata ist vom Claude-Rechner aus gesperrt → dort schaut der Nutzer selbst.
- Echter Bestellabschluss und Löschen (werden bewusst nicht geklickt).

## Lauf 25.12.2026 (/alles-pruefen)
7 echte Fehler mit langen Texten repariert (Warenkorb-Name gequetscht, Beträge umgebrochen, Anfrage-Schild ausserhalb, Plan 32 px zu breit auf 320 px, Plan-Kopf quer 8 Zeilen, Fokus-Rahmen in der Wisch-Leiste abgeschnitten, Text am Startfoto bei 768 px). Gesichert mit `tools/tests/test_optik.py` (5 Tests, laufen mit `tools/tests/run.py`). Danach 0 Befunde.

## Lauf 27.12.2026 (Neugestaltung „ruhig & hochwertig“)
Werkzeug-Lauf 0 Befunde (667 Fotos), dazu Blick als Designer. 8 Fehler repariert: Kopf-Navigation brach als Gast mit dreistelliger Warenkorb-Zahl um („Futter finden“ zweizeilig, auch bei 1920 px); Kopf quer 115 von 390 px hoch (jetzt eine Zeile mit Wisch-Navigation); Plan-Preise bei mehreren Krankheiten nicht auf gleicher Höhe („Passt zu“ jetzt über dem Preis); Schild der Karte doppelt in der Zeile darunter und Mengen brachen zwischen Zahl und Einheit; Schritt-Zahl „2“ allein in einer Zeile (320 px); E-Mail in der Fusszeile mitten im Wort getrennt; 404- und Wartungsseite noch im alten Stil (Mint-Kasten, Arial/Georgia); Admin-Leiste in Grossbuchstaben mit Mittelpunkt, Orange-Flächen unter 4.5:1 Kontrast. Gesichert mit 6 Tests in `tools/tests/test_optik.py`.
