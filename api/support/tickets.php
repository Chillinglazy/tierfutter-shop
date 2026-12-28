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

// Anfragen des Users mit ihren Nachrichten (eine Zeile pro Nachricht), zuletzt geänderte zuerst,
// höchstens SUPPORT_LISTE_MAX_NACHRICHTEN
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
     ORDER BY t.updated_at DESC, t.ticket_id DESC, m.created_at, m.message_id
     LIMIT ' . SUPPORT_LISTE_MAX_NACHRICHTEN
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

// EIGENE ANFRAGE? Nur zu ihr darf der Kunde schreiben. Liest nur diese Anfrage, nicht alle des Kontos.
function is_own_ticket(PDO $pdo, int $userId, int $ticketId): bool {
  if (USE_PROCEDURES) {
    $ticket = (db_call($pdo, 'sp_support_verlauf(?)', [$ticketId])[0] ?? [])[0] ?? null;
    return $ticket !== null && (int) $ticket['user_id'] === $userId;
  }
  $stmt = $pdo->prepare('SELECT 1 FROM support_tickets WHERE ticket_id = ? AND user_id = ?');
  $stmt->execute([$ticketId, $userId]);
  return (bool) $stmt->fetchColumn();
}

// BESTELLUNG zur Anfrage (optional, nur eingeloggt): muss zum eigenen Konto gehören, sonst 422
function own_order_id(PDO $pdo, ?int $userId, mixed $value): ?int {
  if (!$userId || $value === '' || $value === null) return null;
  $orderId = filter_var($value, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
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
  return $orderId;
}

// Neue Anfragen der letzten Stunde, für das Limit SUPPORT_MAX_PER_HOUR: angemeldet nur die des Kontos
// (die IP zählt hier nicht, eine Schulklasse teilt sich eine IP), Gäste nur Gast-Anfragen derselben IP.
function tickets_last_hour(PDO $pdo, ?int $userId, ?string $ip): int {
  if (USE_PROCEDURES) {
    return (int) ((db_call($pdo, 'sp_support_anzahl_stunde(?, ?)', [$userId, $ip])[0] ?? [])[0]['anzahl'] ?? 0);
  }
  $stmt = $userId === null
    ? $pdo->prepare('SELECT COUNT(*) FROM support_tickets
        WHERE created_at > NOW() - INTERVAL 1 HOUR AND user_id IS NULL AND ip_address = ?')
    : $pdo->prepare('SELECT COUNT(*) FROM support_tickets
        WHERE created_at > NOW() - INTERVAL 1 HOUR AND user_id = ?');
  $stmt->execute([$userId ?? $ip]);
  return (int) $stmt->fetchColumn();
}

// ANFRAGE UND ERSTE NACHRICHT ZUSAMMEN SPEICHERN, Antwort: Nummer der Anfrage
function create_ticket(PDO $pdo, ?int $userId, ?int $orderId, string $name, string $email, string $category,
                       string $subject, string $message, ?string $ip): int {
  if (USE_PROCEDURES) {
    db_call($pdo, 'sp_support_anfrage_anlegen(?, ?, ?, ?, ?, ?, ?, ?, @ticket_id)',
      [$userId, $orderId, $name, $email, $category, $subject, $message, $ip]);
    return (int) db_var($pdo, '@ticket_id');
  }
  $pdo->beginTransaction();
  $pdo->prepare('INSERT INTO support_tickets (user_id, order_id, name, email, category, subject, ip_address)
    VALUES (?, ?, ?, ?, ?, ?, ?)')
    ->execute([$userId, $orderId, $name, $email, $category, $subject, $ip]);
  $ticketId = (int) $pdo->lastInsertId();
  $pdo->prepare("INSERT INTO support_messages (ticket_id, sender, author_id, message) VALUES (?, 'kunde', ?, ?)")
    ->execute([$ticketId, $userId, $message]);
  $pdo->commit();
  return $ticketId;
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
  require_valid_name_and_email($name, $email);
  if (!in_array($category, SUPPORT_CATEGORIES, true)) {
    json_response(['error' => 'Bitte eine Kategorie wählen.'], 422);
  }
  if (mb_strlen($subject) < SUPPORT_SUBJECT_MIN || mb_strlen($subject) > SUPPORT_SUBJECT_MAX) {
    json_response(['error' => 'Bitte einen Betreff mit ' . SUPPORT_SUBJECT_MIN . ' bis ' . SUPPORT_SUBJECT_MAX . ' Zeichen eingeben.'], 422);
  }
  $message = support_message($data['message'] ?? '');
  $orderId = own_order_id($pdo, $userId, $data['order_id'] ?? null);

  // SPAM-GRENZEN (erreicht → 429)
  // 1. Pro Stunde: angemeldet pro Konto, Gäste pro Anschluss. Nur bei Gästen wird die IP gespeichert.
  //    db_sperre: Zählen und Speichern nacheinander, damit gleichzeitige Anfragen nicht vorbeikommen.
  $ip = $userId === null ? ip_anschluss() : null;
  $frei = db_sperre($pdo, 'support|' . ($userId ?? $ip));
  if (!$frei || tickets_last_hour($pdo, $userId, $ip) >= SUPPORT_MAX_PER_HOUR) {
    json_response(['error' => 'Du hast in der letzten Stunde schon mehrere Anfragen gesendet. Bitte warte etwas oder schreib an die E-Mail-Adresse unten auf der Seite.'], 429);
  }
  // 2. Zusätzlich alle Konten eines Anschlusses zusammen, gegen viele Wegwerf-Konten (Gäste: siehe 1.)
  if ($userId !== null) {
    bremse_zaehlen('support-ip', ip_anschluss(), SUPPORT_MAX_PRO_ANSCHLUSS, SUPPORT_ANSCHLUSS_GESPERRT);
  }

  // DATENSCHUTZ: alte IP-Adressen entfernen (Fristen in includes/datenschutz.php)
  // und alte erledigte Anfragen löschen (Frist in includes/support.php)
  privacy_cleanup($pdo);
  support_cleanup($pdo);
  json_response(['ticket_id' => create_ticket($pdo, $userId, $orderId, $name, $email, $category, $subject, $message, $ip)], 201);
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
  if (!is_own_ticket($pdo, $userId, $ticketId)) {
    json_response(['error' => 'Diese Anfrage gibt es in deinem Konto nicht.'], 404);
  }
  // SPAM-GRENZE: Antworten aller Konten eines Anschlusses zusammen (erreicht → 429)
  bremse_zaehlen('support-antwort-ip', ip_anschluss(), SUPPORT_MAX_ANTWORTEN_PRO_ANSCHLUSS, SUPPORT_ANTWORTEN_GESPERRT);
  support_add_message($pdo, $ticketId, $userId, 'kunde', $message);
  send_tickets($pdo, $userId);
}

json_response(['error' => 'Unbekannte Aktion.'], 400);
