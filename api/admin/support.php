<?php
// SUPPORT (nur Admins): Anfragen ansehen, beantworten, Status setzen.
// GET  ?status=offen                       → {tickets: [...], open: Anzahl offene, csrf}   (status leer = alle)
// GET  ?ticket_id=3                        → {ticket: {...}, messages: [{sender, message, created_at, author}]}
// POST {action:"reply", ticket_id, message}  mit Header X-CSRF-Token → wie GET ?ticket_id
// POST {action:"status", ticket_id, status}  mit Header X-CSRF-Token → wie GET ?ticket_id
// POST {action:"delete", ticket_id}          mit Header X-CSRF-Token → {deleted: ticket_id}
// Die Liste (GET ohne ticket_id) löscht vorher erledigte Anfragen, die älter als SUPPORT_AUFBEWAHRUNG_MONATE sind;
// die Anzahl steht in "cleaned", die Frist in "keep_months".
require __DIR__ . '/../../includes/config.php';
require __DIR__ . '/../../includes/support.php';
support_errors('Die Support-Tabellen oder -Prozeduren fehlen: update_support.sql und danach procedures.sql (online: 2_procedures-online.sql) importieren.');

$adminId = require_admin($pdo);

// Liste aller Anfragen (optional nur ein Status), offene zuerst
function ticket_list(PDO $pdo, ?string $status): array {
  if (USE_PROCEDURES) {
    $rows = db_call($pdo, 'sp_support_liste(?)', [$status])[0] ?? [];
  } else {
    $stmt = $pdo->prepare(
      "SELECT t.ticket_id, t.user_id, t.order_id, t.name, t.email, t.category, t.subject, t.status,
              t.created_at, t.updated_at, COUNT(m.message_id) AS messages,
              SUBSTRING_INDEX(GROUP_CONCAT(m.sender ORDER BY m.created_at DESC, m.message_id DESC), ',', 1) AS last_sender
       FROM support_tickets t
       LEFT JOIN support_messages m ON m.ticket_id = t.ticket_id
       WHERE ? IS NULL OR t.status = ?
       GROUP BY t.ticket_id, t.user_id, t.order_id, t.name, t.email, t.category, t.subject, t.status, t.created_at, t.updated_at
       ORDER BY FIELD(t.status, 'offen', 'in Bearbeitung', 'erledigt'), t.updated_at DESC, t.ticket_id DESC"
    );
    $stmt->execute([$status, $status]);
    $rows = $stmt->fetchAll();
  }
  return array_map(fn($r) => [
    'ticket_id' => (int) $r['ticket_id'],
    'guest' => $r['user_id'] === null,
    'order_id' => $r['order_id'] === null ? null : (int) $r['order_id'],
    'name' => $r['name'],
    'email' => $r['email'],
    'category' => $r['category'],
    'subject' => $r['subject'],
    'status' => $r['status'],
    'created_at' => $r['created_at'],
    'updated_at' => $r['updated_at'],
    'messages' => (int) $r['messages'],
    'last_sender' => $r['last_sender'],
  ], $rows);
}

// Eine Anfrage mit allen Nachrichten senden
function send_ticket(PDO $pdo, int $ticketId): never {
  if (USE_PROCEDURES) {
    $sets = db_call($pdo, 'sp_support_verlauf(?)', [$ticketId]);
    $ticket = ($sets[0] ?? [])[0] ?? null;
    $messages = $sets[1] ?? [];
  } else {
    $stmt = $pdo->prepare('SELECT ticket_id, user_id, order_id, name, email, category, subject, status, created_at, updated_at
      FROM support_tickets WHERE ticket_id = ?');
    $stmt->execute([$ticketId]);
    $ticket = $stmt->fetch() ?: null;
    $stmt = $pdo->prepare('SELECT m.message_id, m.sender, m.message, m.created_at, u.name AS author
      FROM support_messages m LEFT JOIN users u ON u.user_id = m.author_id
      WHERE m.ticket_id = ? ORDER BY m.created_at, m.message_id');
    $stmt->execute([$ticketId]);
    $messages = $stmt->fetchAll();
  }
  if (!$ticket) {
    json_response(['error' => 'Diese Anfrage gibt es nicht.'], 404);
  }
  json_response([
    'ticket' => [
      'ticket_id' => (int) $ticket['ticket_id'],
      'guest' => $ticket['user_id'] === null,
      'order_id' => $ticket['order_id'] === null ? null : (int) $ticket['order_id'],
      'name' => $ticket['name'],
      'email' => $ticket['email'],
      'category' => $ticket['category'],
      'subject' => $ticket['subject'],
      'status' => $ticket['status'],
      'created_at' => $ticket['created_at'],
      'updated_at' => $ticket['updated_at'],
    ],
    'messages' => array_map(fn($m) => [
      'sender' => $m['sender'],
      'message' => $m['message'],
      'created_at' => $m['created_at'],
      'author' => $m['author'],
    ], $messages),
  ]);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  if (isset($_GET['ticket_id'])) {
    send_ticket($pdo, support_ticket_id($_GET['ticket_id']));
  }
  $status = $_GET['status'] ?? '';
  if ($status !== '' && !in_array($status, SUPPORT_STATUS, true)) {
    json_response(['error' => 'Unbekannter Status.'], 400);
  }
  privacy_cleanup($pdo); // DATENSCHUTZ: alte IP-Adressen entfernen (Fristen in includes/datenschutz.php)
  $cleaned = support_cleanup($pdo);
  $all = ticket_list($pdo, null);
  json_response([
    'tickets' => $status === '' ? $all : array_values(array_filter($all, fn($t) => $t['status'] === $status)),
    'open' => count(array_filter($all, fn($t) => $t['status'] === 'offen')),
    'statuses' => SUPPORT_STATUS,
    'cleaned' => $cleaned,
    'keep_months' => SUPPORT_AUFBEWAHRUNG_MONATE,
    'csrf' => csrf_token(),
  ]);
}

// ÄNDERUNGEN: nur mit gültigem CSRF-Token
$data = read_json_post();
check_csrf();
$ticketId = support_ticket_id($data['ticket_id'] ?? null);
$action = $data['action'] ?? '';

if ($action === 'reply') {
  $message = support_message($data['message'] ?? '');
  if (support_message_count($pdo, $ticketId) === 0) {
    json_response(['error' => 'Diese Anfrage gibt es nicht.'], 404);
  }
  support_add_message($pdo, $ticketId, $adminId, 'support', $message);
  send_ticket($pdo, $ticketId);
}

if ($action === 'status') {
  $status = $data['status'] ?? '';
  if (!in_array($status, SUPPORT_STATUS, true)) {
    json_response(['error' => 'Unbekannter Status.'], 400);
  }
  if (USE_PROCEDURES) {
    try {
      db_call($pdo, 'sp_support_status(?, ?)', [$ticketId, $status]);
    } catch (PDOException $e) {
      json_response(['error' => 'Diese Anfrage gibt es nicht.'], 404);
    }
  } else {
    $pdo->prepare('UPDATE support_tickets SET status = ?, updated_at = NOW() WHERE ticket_id = ?')->execute([$status, $ticketId]);
  }
  send_ticket($pdo, $ticketId);
}

if ($action === 'delete') {
  if (!support_delete($pdo, $ticketId)) {
    json_response(['error' => 'Diese Anfrage gibt es nicht (mehr).'], 404);
  }
  json_response(['deleted' => $ticketId]);
}

json_response(['error' => 'Unbekannte Aktion.'], 400);
