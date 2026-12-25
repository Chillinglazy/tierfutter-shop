<?php
// SUPPORT: gemeinsame Regeln für api/support/tickets.php (Kunden) und api/admin/support.php (Admins).
// Wird nach config.php eingebunden.

const SUPPORT_CATEGORIES = ['Bestellung', 'Produkt', 'Ernährungsplan', 'Konto', 'Sonstiges']; // gleich wie chk_support_tickets_category
const SUPPORT_STATUS = ['offen', 'in Bearbeitung', 'erledigt'];                              // gleich wie chk_support_tickets_status
const SUPPORT_MAX_MESSAGE = 2000;  // Zeichen pro Nachricht
const SUPPORT_MAX_PER_HOUR = 5;    // neue Anfragen pro Stunde (pro Konto bzw. IP-Adresse)
const SUPPORT_MAX_MESSAGES = 50;   // Nachrichten pro Anfrage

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
    json_response(['error' => 'Bitte eine Nachricht mit höchstens ' . SUPPORT_MAX_MESSAGE . ' Zeichen eingeben.'], 422);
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

// Nachricht speichern (Kunde oder Support). Der Status ändert sich mit:
// Kunde schreibt zu einer erledigten Anfrage → wieder offen; Support antwortet auf eine offene → in Bearbeitung.
// customer_unread: Antwort vom Support → 1 (Zahl beim Kunden), Nachricht vom Kunden → 0 (er hat alles gesehen).
function support_add_message(PDO $pdo, int $ticketId, int $userId, string $sender, string $text): void {
  if (support_message_count($pdo, $ticketId) >= SUPPORT_MAX_MESSAGES) {
    json_response(['error' => 'Diese Anfrage hat schon sehr viele Nachrichten. Bitte eine neue Anfrage stellen.'], 400);
  }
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
