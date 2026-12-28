<?php
// SUPPORT: gemeinsame Regeln für api/support/tickets.php (Kunden) und api/admin/support.php (Admins).
// Wird nach config.php eingebunden.

const SUPPORT_CATEGORIES = ['Bestellung', 'Produkt', 'Ernährungsplan', 'Konto', 'Sonstiges']; // gleich wie chk_support_tickets_category
const SUPPORT_STATUS = ['offen', 'in Bearbeitung', 'erledigt'];                              // gleich wie chk_support_tickets_status
const SUPPORT_MAX_MESSAGE = 2000;  // Zeichen pro Nachricht
const SUPPORT_SUBJECT_MIN = 3;     // Zeichen im Betreff (VARCHAR(120) in schema.sql)
const SUPPORT_SUBJECT_MAX = 120;
const SUPPORT_MAX_PER_HOUR = 5;    // neue Anfragen pro Stunde (angemeldet pro Konto, Gäste pro Internet-Anschluss)
// Gemeinsamer Schluss der beiden Meldungen „Anschluss gesperrt“ (%d = Wartezeit, setzt bremse_zaehlen() ein)
const SUPPORT_SPAETER_ODER_EMAIL = 'Bitte in %d Minuten erneut versuchen oder schreib an die E-Mail-Adresse unten auf der Seite.';
// Zusätzlich für Angemeldete: neue Anfragen aller Konten eines Internet-Anschlusses zusammen im Zeitfenster
// der Anmelde-Bremse (LOGIN_SPERRE_SEKUNDEN = 15 Minuten). Gegen viele Wegwerf-Konten; eine Schulklasse
// kommt normalerweise nicht so weit.
const SUPPORT_MAX_PRO_ANSCHLUSS = 50;
const SUPPORT_ANSCHLUSS_GESPERRT = 'Von diesem Internet-Anschluss kamen gerade sehr viele Anfragen. ' . SUPPORT_SPAETER_ODER_EMAIL;
const SUPPORT_MAX_MESSAGES = 50;   // Nachrichten pro Anfrage
// Antworten aller Konten eines Internet-Anschlusses zusammen, gleiches Zeitfenster. Ohne diese Grenze könnten
// viele Konten ihre Anfragen gleichzeitig mit je SUPPORT_MAX_MESSAGES Nachrichten füllen.
const SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS = 200;
const SUPPORT_ANTWORTEN_GESPERRT = 'Von diesem Internet-Anschluss kamen gerade sehr viele Nachrichten. ' . SUPPORT_SPAETER_ODER_EMAIL;
// SCHUTZ VOR ABSTURZ: „Meine Support-Anfragen“ liefert höchstens so viele Nachrichten, zuletzt geänderte Anfragen
// zuerst. Ohne Grenze sprengte ein Konto mit rund 100 vollen Anfragen den Arbeitsspeicher von PHP. Normale Kunden
// kommen nie so weit (wären 20 volle Anfragen). Gleiche Zahl in sp_support_meine (database/procedures.sql).
const SUPPORT_LISTE_MAX_NACHRICHTEN = 1000;
const SUPPORT_AUFBEWAHRUNG_MONATE = 12; // erledigte Anfragen werden so lange nach der letzten Änderung gelöscht (Datenschutz)

// AUSFALL: Fehlen die Support-Tabellen (1146), eine Spalte (1054, z. B. customer_unread vor
// update_support_ungelesen.sql) oder -Prozeduren (1305), weil die Updates noch nicht importiert sind,
// kommt eine verständliche Meldung statt "Serverfehler".
function support_errors(string $text): void {
  set_exception_handler(function (Throwable $e) use ($text) {
    error_log((string) $e);
    $missing = $e instanceof PDOException && in_array($e->errorInfo[1] ?? 0, [1054, 1146, 1305], true);
    json_response(['error' => $missing ? $text : 'Serverfehler. Bitte später erneut versuchen.'], 500);
  });
}

// Nachrichtentext prüfen: nicht leer, höchstens SUPPORT_MAX_MESSAGE Zeichen.
function support_message(mixed $value): string {
  $text = trim(str_replace("\r\n", "\n", (string) $value));
  if ($text === '' || mb_strlen($text) > SUPPORT_MAX_MESSAGE) {
    json_response(['error' => $text === ''
      ? 'Bitte eine Nachricht eingeben.'
      : 'Die Nachricht ist zu lang (höchstens ' . SUPPORT_MAX_MESSAGE . ' Zeichen).'], 422);
  }
  return $text;
}

// Nummer einer Anfrage aus dem Request (positive Ganzzahl).
function support_ticket_id(mixed $value): int {
  $id = filter_var($value, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
  if ($id === false) {
    json_response(['error' => 'Ungültige Anfrage-Nummer.'], 400);
  }
  return $id;
}

// Anzahl Nachrichten einer Anfrage (Schutz gegen endlose Verläufe).
function support_message_count(PDO $pdo, int $ticketId): int {
  if (USE_PROCEDURES) {
    return count(db_call($pdo, 'sp_support_verlauf(?)', [$ticketId])[1] ?? []);
  }
  $stmt = $pdo->prepare('SELECT COUNT(*) FROM support_messages WHERE ticket_id = ?');
  $stmt->execute([$ticketId]);
  return (int) $stmt->fetchColumn();
}

// LÖSCHEN: eine Anfrage mit allen Nachrichten (support_messages folgt per ON DELETE CASCADE).
// Gibt false zurück, wenn es die Anfrage nicht gibt.
function support_delete(PDO $pdo, int $ticketId): bool {
  if (USE_PROCEDURES) {
    return (int) ((db_call($pdo, 'sp_support_loeschen(?)', [$ticketId])[0] ?? [])[0]['geloescht'] ?? 0) > 0;
  }
  $stmt = $pdo->prepare('DELETE FROM support_tickets WHERE ticket_id = ?');
  $stmt->execute([$ticketId]);
  return $stmt->rowCount() > 0;
}

// AUFRÄUMEN: erledigte Anfragen löschen, die seit SUPPORT_AUFBEWAHRUNG_MONATE nicht mehr geändert wurden.
// Läuft bei jeder Admin-Liste und jeder neuen Anfrage mit (kurze Abfrage, kein Zeitplan nötig). Gibt die Anzahl zurück.
// AUSFALL: Fehlt z. B. die Prozedur, weil procedures.sql noch nicht neu importiert ist, wird nur nicht aufgeräumt –
// Liste und neue Anfragen funktionieren trotzdem (Fehler steht im PHP-Fehlerlog).
function support_cleanup(PDO $pdo): int {
  try {
    if (USE_PROCEDURES) {
      return (int) ((db_call($pdo, 'sp_support_aufraeumen(?)', [SUPPORT_AUFBEWAHRUNG_MONATE])[0] ?? [])[0]['geloescht'] ?? 0);
    }
    $stmt = $pdo->prepare("DELETE FROM support_tickets
      WHERE status = 'erledigt' AND updated_at < NOW() - INTERVAL ? MONTH");
    $stmt->execute([SUPPORT_AUFBEWAHRUNG_MONATE]);
    return $stmt->rowCount();
  } catch (PDOException $e) {
    error_log('Support aufräumen fehlgeschlagen: ' . $e->getMessage());
    return 0;
  }
}

// Nachricht speichern (Kunde oder Support). Der Status ändert sich mit:
// Kunde schreibt zu einer erledigten Anfrage → wieder offen; Support antwortet auf eine offene → in Bearbeitung.
// customer_unread: Antwort vom Support → 1 (Zahl beim Kunden), Nachricht vom Kunden → 0 (er hat alles gesehen).
// db_sperre: Zählen und Speichern pro Anfrage nacheinander, sonst kommen gleichzeitige Nachrichten an
// SUPPORT_MAX_MESSAGES vorbei.
// SPAM-GRENZE: Kunden-Nachrichten aller Konten eines Anschlusses zusammen (erreicht → 429). Erst nach der Prüfung auf
// volle Anfragen: Abgelehnte Nachrichten zählen nicht, sonst sperrt ein Konto mit einer vollen Anfrage alle am Anschluss.
function support_add_message(PDO $pdo, int $ticketId, int $userId, string $sender, string $text): void {
  $sperre = 'support-nachricht|' . $ticketId;
  if (!db_sperre($pdo, $sperre)) {
    json_response(['error' => 'Zu dieser Anfrage kommen gerade sehr viele Nachrichten. Bitte versuch es gleich nochmals.'], 429);
  }
  if (support_message_count($pdo, $ticketId) >= SUPPORT_MAX_MESSAGES) {
    json_response(['error' => 'Diese Anfrage hat schon sehr viele Nachrichten. Bitte eine neue Anfrage stellen.'], 400);
  }
  if ($sender === 'kunde') {
    bremse_zaehlen('support-antwort-ip', ip_anschluss(), SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS, SUPPORT_ANTWORTEN_GESPERRT);
  }
  support_save_message($pdo, $ticketId, $userId, $sender, $text);
  db_sperre_freigeben($pdo, $sperre);
}

// Nachricht und neuen Stand der Anfrage zusammen speichern (nur über support_add_message aufrufen).
function support_save_message(PDO $pdo, int $ticketId, int $userId, string $sender, string $text): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_nachricht(?, ?, ?, ?)', [$ticketId, $userId, $sender, $text]);
    return;
  }
  $pdo->beginTransaction();
  $pdo->prepare('INSERT INTO support_messages (ticket_id, sender, author_id, message) VALUES (?, ?, ?, ?)')
    ->execute([$ticketId, $sender, $userId, $text]);
  $pdo->prepare("UPDATE support_tickets
    SET updated_at = NOW(),
        customer_unread = (? = 'support'),
        status = CASE
          WHEN ? = 'kunde' AND status = 'erledigt' THEN 'offen'
          WHEN ? = 'support' AND status = 'offen' THEN 'in Bearbeitung'
          ELSE status END
    WHERE ticket_id = ?")
    ->execute([$sender, $sender, $sender, $ticketId]);
  $pdo->commit();
}
