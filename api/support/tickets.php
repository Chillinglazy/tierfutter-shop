<?php
// SUPPORT-ANFRAGEN der Kunden.
// GET                                                                  → Meine Anfragen (Login nötig)
// GET ?unread                                                          → {unread: Anzahl Anfragen mit ungelesener Support-Antwort}
// POST {"action":"read"}                                               → alle eigenen Antworten als gelesen markieren, {unread: 0}
// POST {"action":"create","name","email","category","subject","message","order_id"?,"website"}
//      → neue Anfrage, auch als Gast. Antwort 201 {ticket_id}
//      ("account": true = Browser zeigt den Kunden als angemeldet; Session abgelaufen → 401)
// POST {"action":"reply","ticket_id":3,"message":"…"}                  → Antwort des Kunden (Login nötig), Antwort = Liste
// Liste: {tickets: [{ticket_id, order_id, category, subject, status, unread, created_at, updated_at,
//                    messages: [{sender, message, created_at}]}]}
require __DIR__ . '/../../includes/config.php';
require __DIR__ . '/../../includes/support.php';
support_errors('Der Support ist gerade nicht erreichbar. Bitte schreib uns an aiyana.leemann@tierfutter-shop.ch.');

// Anfragen des Users mit allen Nachrichten (eine Zeile pro Nachricht), zuletzt geänderte zuerst
function ticket_rows(PDO $pdo, int $userId): array {
  if (USE_PROCEDURES) {
    return db_call($pdo, 'sp_support_meine(?)', [$userId])[0] ?? [];
  }
  $stmt = $pdo->prepare(
    'SELECT t.ticket_id, t.order_id, t.category, t.subject, t.status, t.customer_unread, t.created_at, t.updated_at,
            m.message_id, m.sender, m.message, m.created_at AS message_at
     FROM support_tickets t
     JOIN support_messages m ON m.ticket_id = t.ticket_id
     WHERE t.user_id = ?
     ORDER BY t.updated_at DESC, t.ticket_id DESC, m.created_at, m.message_id'
  );
  $stmt->execute([$userId]);
  return $stmt->fetchAll();
}

// Zeilen nach Anfrage gruppieren und als JSON senden
function send_tickets(PDO $pdo, int $userId): never {
  $tickets = [];
  foreach (ticket_rows($pdo, $userId) as $row) {
    $id = (int) $row['ticket_id'];
    $tickets[$id] ??= [
      'ticket_id' => $id,
      'order_id' => $row['order_id'] === null ? null : (int) $row['order_id'],
      'category' => $row['category'],
      'subject' => $row['subject'],
      'status' => $row['status'],
      'unread' => (bool) $row['customer_unread'],
      'created_at' => $row['created_at'],
      'updated_at' => $row['updated_at'],
      'messages' => [],
    ];
    $tickets[$id]['messages'][] = ['sender' => $row['sender'], 'message' => $row['message'], 'created_at' => $row['message_at']];
  }
  json_response(['tickets' => array_values($tickets)]);
}

// UNGELESEN: Anzahl eigener Anfragen mit neuer Support-Antwort (für die Zahl im Header)
function unread_count(PDO $pdo, int $userId): int {
  if (USE_PROCEDURES) {
    return (int) ((db_call($pdo, 'sp_support_ungelesen(?)', [$userId])[0] ?? [])[0]['anzahl'] ?? 0);
  }
  $stmt = $pdo->prepare('SELECT COUNT(*) FROM support_tickets WHERE user_id = ? AND customer_unread = 1');
  $stmt->execute([$userId]);
  return (int) $stmt->fetchColumn();
}

// GELESEN: Der Kunde hat "Meine Anfragen" geöffnet und damit alle Antworten gesehen
function mark_read(PDO $pdo, int $userId): void {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_gelesen(?)', [$userId]);
    return;
  }
  $pdo->prepare('UPDATE support_tickets SET customer_unread = 0 WHERE user_id = ? AND customer_unread = 1')
    ->execute([$userId]);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  $userId = require_login();
  if (isset($_GET['unread'])) {
    json_response(['unread' => unread_count($pdo, $userId)]);
  }
  send_tickets($pdo, $userId);
}

$data = read_json_post();
$action = $data['action'] ?? '';

if ($action === 'create') {
  require_session_if_account($data);
  // SPAM-SCHUTZ: Das Feld "website" ist für Menschen unsichtbar und bleibt leer.
  if (trim((string) ($data['website'] ?? '')) !== '') {
    json_response(['error' => 'Die Anfrage konnte nicht gesendet werden.'], 400);
  }

  // EINGABEN PRÜFEN (eingeloggt: Name und E-Mail aus der Session, nicht aus dem Request)
  $userId = empty($_SESSION['user_id']) ? null : (int) $_SESSION['user_id'];
  $name = trim((string) ($userId ? ($_SESSION['name'] ?? '') : ($data['name'] ?? '')));
  $email = strtolower(trim((string) ($userId && !empty($_SESSION['email']) ? $_SESSION['email'] : ($data['email'] ?? ''))));
  $category = $data['category'] ?? '';
  $subject = trim((string) ($data['subject'] ?? ''));
  if ($name === '' || mb_strlen($name) > 100) {
    json_response(['error' => 'Bitte einen Namen mit höchstens 100 Zeichen eingeben.'], 422);
  }
  if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 255) {
    json_response(['error' => 'Bitte eine gültige E-Mail-Adresse eingeben.'], 422);
  }
  if (!in_array($category, SUPPORT_CATEGORIES, true)) {
    json_response(['error' => 'Bitte eine Kategorie wählen.'], 422);
  }
  if (mb_strlen($subject) < 3 || mb_strlen($subject) > 120) {
    json_response(['error' => 'Bitte einen Betreff mit 3 bis 120 Zeichen eingeben.'], 422);
  }
  $message = support_message($data['message'] ?? '');

  // BESTELLUNG (optional, nur eingeloggt): muss zum eigenen Konto gehören
  $orderId = null;
  if ($userId && ($data['order_id'] ?? '') !== '' && ($data['order_id'] ?? null) !== null) {
    $orderId = filter_var($data['order_id'], FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
    if (USE_PROCEDURES) {
      $own = in_array($orderId, array_map(fn($r) => (int) $r['order_id'], db_call($pdo, 'sp_bestellungen_anzeigen(?)', [$userId])[0] ?? []), true);
    } else {
      $stmt = $pdo->prepare('SELECT 1 FROM orders WHERE order_id = ? AND user_id = ?');
      $stmt->execute([$orderId === false ? 0 : $orderId, $userId]);
      $own = (bool) $stmt->fetchColumn();
    }
    if ($orderId === false || !$own) {
      json_response(['error' => 'Diese Bestellung gehört nicht zu deinem Konto.'], 422);
    }
  }

  // HÖCHSTENS 5 ANFRAGEN PRO STUNDE (pro Konto bzw. IP-Adresse)
  $ip = $_SERVER['REMOTE_ADDR'] ?? null;
  if (USE_PROCEDURES) {
    $count = (int) ((db_call($pdo, 'sp_support_anzahl_stunde(?, ?)', [$userId, $ip])[0] ?? [])[0]['anzahl'] ?? 0);
  } else {
    $stmt = $pdo->prepare('SELECT COUNT(*) FROM support_tickets
      WHERE created_at > NOW() - INTERVAL 1 HOUR AND (user_id = ? OR ip_address = ?)');
    $stmt->execute([$userId, $ip]);
    $count = (int) $stmt->fetchColumn();
  }
  if ($count >= SUPPORT_MAX_PER_HOUR) {
    json_response(['error' => 'Du hast in der letzten Stunde schon mehrere Anfragen gesendet. Bitte warte etwas oder schreib an die E-Mail-Adresse unten auf der Seite.'], 429);
  }

  // DATENSCHUTZ: alte erledigte Anfragen löschen (Frist in includes/support.php)
  support_cleanup($pdo);

  // ANFRAGE UND ERSTE NACHRICHT ZUSAMMEN SPEICHERN
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_anfrage_anlegen(?, ?, ?, ?, ?, ?, ?, ?, @ticket_id)',
      [$userId, $orderId, $name, $email, $category, $subject, $message, $ip]);
    $ticketId = (int) db_var($pdo, '@ticket_id');
  } else {
    $pdo->beginTransaction();
    $pdo->prepare('INSERT INTO support_tickets (user_id, order_id, name, email, category, subject, ip_address)
      VALUES (?, ?, ?, ?, ?, ?, ?)')
      ->execute([$userId, $orderId, $name, $email, $category, $subject, $ip]);
    $ticketId = (int) $pdo->lastInsertId();
    $pdo->prepare("INSERT INTO support_messages (ticket_id, sender, author_id, message) VALUES (?, 'kunde', ?, ?)")
      ->execute([$ticketId, $userId, $message]);
    $pdo->commit();
  }
  json_response(['ticket_id' => $ticketId], 201);
}

if ($action === 'read') {
  mark_read($pdo, require_login());
  json_response(['unread' => 0]);
}

if ($action === 'reply') {
  $userId = require_login();
  $ticketId = support_ticket_id($data['ticket_id'] ?? null);
  $message = support_message($data['message'] ?? '');
  // Nur zu eigenen Anfragen schreiben (user_id aus der Session)
  $own = in_array($ticketId, array_map(fn($r) => (int) $r['ticket_id'], ticket_rows($pdo, $userId)), true);
  if (!$own) {
    json_response(['error' => 'Diese Anfrage gibt es in deinem Konto nicht.'], 404);
  }
  support_add_message($pdo, $ticketId, $userId, 'kunde', $message);
  send_tickets($pdo, $userId);
}

json_response(['error' => 'Unbekannte Aktion.'], 400);
