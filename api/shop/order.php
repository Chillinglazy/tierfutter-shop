<?php
// BESTELLEN: für Gäste und eingeloggte User.
// POST {first_name, last_name, email, phone, street, zip, city, payment_method,
//       terms, privacy, newsletter, items: {product_id: menge}}
// Eingeloggt: Positionen kommen aus dem Warenkorb in der Datenbank, items dient nur zum Vergleich.
// Gast: Positionen aus items. Preise kommen immer aus der Datenbank, nie aus der Anfrage.
// account: true schickt der Browser, solange er den Kunden als angemeldet anzeigt (Session abgelaufen → 401).
// Eingeloggt schickt der Browser in items, was er als Warenkorb anzeigt. Weicht der Warenkorb im Konto
// davon ab (z. B. in einem anderen Fenster geändert oder angemeldet) → 409, nichts wird bestellt.
// Antwort: {order_id, total}
require __DIR__ . '/../../includes/config.php';

const PAYMENT_METHODS = ['Rechnung', 'TWINT', 'Kreditkarte']; // gleich wie CHECK in schema.sql
// HÖCHSTLÄNGEN wie die Spalten in schema.sql (orders)
const NAME_MAX = 50;      // first_name, last_name, city
const STREET_MAX = 100;
const PHONE_MAX = 30;
const PHONE_MIN_DIGITS = 7;
const EMPTY_CART = 'Dein Warenkorb ist leer.';
const CART_CHANGED = 'Dein Warenkorb wurde inzwischen in einem anderen Fenster geändert. Er wird jetzt neu angezeigt – bitte prüfe ihn und bestelle dann nochmals.';
const LOGGED_IN_ELSEWHERE = 'Du hast dich inzwischen in einem anderen Fenster angemeldet. Jetzt wird dein Warenkorb im Konto angezeigt – bitte prüfe ihn und bestelle dann nochmals.';

$data = read_json_post();
require_session_if_account($data);
$userId = empty($_SESSION['user_id']) ? null : (int) $_SESSION['user_id'];

// Text aus der Anfrage lesen, Leerzeichen am Rand entfernen
function text_field(array $data, string $key): string {
  return trim((string) ($data[$key] ?? ''));
}

// Positionen aus der Anfrage: {product_id: menge}, ungültige Einträge und fehlende Produkte weglassen.
// Gast: das wird bestellt. Eingeloggt: das zeigt der Browser an (Vergleich in cart_as_shown).
function requested_items(PDO $pdo, array $data): array {
  $items = [];
  foreach (cart_lines($data['items'] ?? null) as $id => $qty) {
    $productId = filter_var($id, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
    $quantity = filter_var($qty, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1, 'max_range' => MAX_QUANTITY]]);
    if ($productId !== false && $quantity !== false) $items[$productId] = $quantity;
  }
  return only_existing_products($pdo, $items);
}

// KONTO-WARENKORB = ANZEIGE? Bestellt wird nur, was der Kunde gesehen hat (items der Anfrage).
// Ohne items (älterer Browser-Stand) wird nicht verglichen.
function cart_as_shown(PDO $pdo, array $cart, array $data): bool {
  if (!is_array($data['items'] ?? null)) return true;
  $actual = [];
  foreach ($cart as $id => $qty) $actual[(int) $id] = (int) $qty;
  return $actual == requested_items($pdo, $data);
}

// Antwort 409: Warenkorb neu anzeigen lassen (der Browser holt ihn bei diesem Status neu)
function cart_changed_response(array $data): never {
  json_response(['error' => ($data['account'] ?? false) === true ? CART_CHANGED : LOGGED_IN_ELSEWHERE], 409);
}

// EINGABEN PRÜFEN: Liste lesbarer Fehler (leer = alles in Ordnung)
function order_errors(array $order, array $data): array {
  $errors = [];
  foreach (['first_name' => 'Vorname', 'last_name' => 'Nachname', 'city' => 'Ort'] as $key => $label) {
    if ($order[$key] === '' || mb_strlen($order[$key]) > NAME_MAX) $errors[] = "$label fehlt oder ist zu lang.";
  }
  if ($order['street'] === '' || mb_strlen($order['street']) > STREET_MAX) $errors[] = 'Strasse fehlt oder ist zu lang.';
  if (!is_valid_email($order['email'])) $errors[] = EMAIL_INVALID;
  // Telefon: Ziffern, Leerzeichen, + ( ) / -, mindestens 7 Ziffern
  $digits = preg_replace('/\D/', '', $order['phone']);
  if (!preg_match('/^\+?[0-9 ()\/-]+$/', $order['phone']) || strlen($digits) < PHONE_MIN_DIGITS || strlen($order['phone']) > PHONE_MAX) $errors[] = 'Bitte eine gültige Telefonnummer eingeben.';
  if (!preg_match('/^[1-9][0-9]{3}$/', $order['zip'])) $errors[] = 'Bitte eine gültige Schweizer PLZ (4 Ziffern) eingeben.';
  if (!in_array($order['payment_method'], PAYMENT_METHODS, true)) $errors[] = 'Bitte eine Zahlungsart wählen.';
  // Pflicht: AGB und Datenschutz (auch hier prüfen, nicht nur im Browser)
  if (($data['terms'] ?? false) !== true || ($data['privacy'] ?? false) !== true) {
    $errors[] = 'Bitte AGB und Datenschutzerklärung akzeptieren.';
  }
  return $errors;
}

// MIT STORED PROCEDURES (database/procedures.sql). Antwort: [order_id, total]
// Eingeloggt: sp_bestellung_aufgeben macht alles in einer eigenen Transaktion
// (Warenkorb sperren, Bestellung + Positionen speichern, Warenkorb leeren).
// Gast: Kopf, Positionen und Total mit drei Prozeduren in einer Transaktion von PHP.
function place_order_procedures(PDO $pdo, ?int $userId, array $order, array $data): array {
  $orderParams = array_values($order);
  if ($userId) {
    if (!cart_as_shown($pdo, account_cart_procedures($pdo, $userId), $data)) cart_changed_response($data);
    try {
      db_call($pdo, 'sp_bestellung_aufgeben(?, ?, ?, ?, ?, ?, ?, ?, ?, @order_id)', [$userId, ...$orderParams]);
    } catch (PDOException $e) {
      if ($e->getCode() === '45000') json_response(['error' => EMPTY_CART], 422); // SIGNAL der Prozedur
      throw $e;
    }
    $orderId = (int) db_var($pdo, '@order_id');
    return [$orderId, (float) db_call($pdo, 'sp_bestellung_total_berechnen(?)', [$orderId])[0][0]['total']];
  }

  $items = requested_items($pdo, $data);
  if (!$items) json_response(['error' => EMPTY_CART], 422);
  $pdo->beginTransaction();
  try {
    db_call($pdo, 'sp_gastbestellung_anlegen(?, ?, ?, ?, ?, ?, ?, ?, @order_id)', $orderParams);
    $orderId = (int) db_var($pdo, '@order_id');
    foreach ($items as $productId => $quantity) {
      db_call($pdo, 'sp_bestellposition_hinzufuegen(?, ?, ?)', [$orderId, $productId, $quantity]);
    }
    $result = db_call($pdo, 'sp_bestellung_total_berechnen(?)', [$orderId])[0][0];
    if ((int) $result['positionen'] === 0) {
      // Keines der Produkte gibt es (mehr): nichts speichern
      $pdo->rollBack();
      json_response(['error' => EMPTY_CART], 422);
    }
    $pdo->commit();
  } catch (Throwable $e) {
    if ($pdo->inTransaction()) $pdo->rollBack();
    throw $e;
  }
  return [$orderId, (float) $result['total']];
}

// Warenkorb des Users {product_id: menge} über die Prozedur (zum Vergleich mit der Anzeige)
function account_cart_procedures(PDO $pdo, int $userId): array {
  $cart = [];
  foreach (db_call($pdo, 'sp_warenkorb_anzeigen(?)', [$userId])[0] ?? [] as $row) {
    $cart[$row['product_id']] = $row['quantity'];
  }
  return $cart;
}

// OHNE STORED PROCEDURES (Notlösung, DB_PROCEDURES = false). Antwort: [order_id, total]
// Alles in einer Transaktion: Warenkorb lesen, Bestellung speichern, Warenkorb leeren,
// Newsletter. Geht etwas schief, wird nichts gespeichert.
function place_order_sql(PDO $pdo, ?int $userId, array $order, array $data): array {
  $pdo->beginTransaction();
  $items = $userId ? locked_cart_items($pdo, $userId) : requested_items($pdo, $data);
  if ($userId && !cart_as_shown($pdo, $items, $data)) {
    $pdo->rollBack();
    cart_changed_response($data);
  }
  $products = current_products($pdo, $items);
  if (!$products) {
    $pdo->rollBack();
    json_response(['error' => EMPTY_CART], 422);
  }

  // Gesamtpreis in Rappen rechnen, damit keine Rundungsfehler entstehen
  $totalCents = 0;
  foreach ($products as $id => $p) {
    $totalCents += (int) round($p['price'] * 100) * $items[$id];
  }
  $total = $totalCents / 100;

  // SPEICHERN: Bestellung, Positionen, Warenkorb leeren, Newsletter
  try {
    $pdo->prepare(
      'INSERT INTO orders (user_id, first_name, last_name, email, phone, street, zip, city,
                           payment_method, total, terms_accepted_at, privacy_accepted_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NOW(), NOW())'
    )->execute([$userId, ...array_values($order), $total]);
    $orderId = (int) $pdo->lastInsertId();

    $insertItem = $pdo->prepare(
      'INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity) VALUES (?, ?, ?, ?, ?)'
    );
    foreach ($products as $id => $p) {
      $insertItem->execute([$orderId, $id, $p['name'], $p['price'], $items[$id]]);
    }

    if ($userId) {
      $pdo->prepare('DELETE ci FROM cart_items ci JOIN carts c ON c.cart_id = ci.cart_id WHERE c.user_id = ?')
        ->execute([$userId]);
    }

    // Newsletter nur mit ausdrücklicher Zustimmung. Schon angemeldet: nichts tun.
    if (($data['newsletter'] ?? false) === true) {
      $pdo->prepare('INSERT IGNORE INTO newsletter (email) VALUES (?)')->execute([$order['email']]);
    }

    $pdo->commit();
  } catch (Throwable $e) {
    $pdo->rollBack();
    throw $e;
  }
  return [$orderId, $total];
}

// Warenkorb des Users {product_id: menge}. FOR UPDATE sperrt ihn, bis die Bestellung gespeichert ist.
// So geht kein Produkt verloren, das gleichzeitig in einem anderen Tab hinzugefügt wird.
function locked_cart_items(PDO $pdo, int $userId): array {
  $stmt = $pdo->prepare(
    'SELECT ci.product_id, ci.quantity FROM cart_items ci
     JOIN carts c ON c.cart_id = ci.cart_id WHERE c.user_id = ? FOR UPDATE'
  );
  $stmt->execute([$userId]);
  return $stmt->fetchAll(PDO::FETCH_KEY_PAIR);
}

// Aktuelle Namen und Preise der Produkte aus der Datenbank {product_id: {name, price}}
function current_products(PDO $pdo, array $items): array {
  if (!$items) return [];
  $placeholders = implode(',', array_fill(0, count($items), '?'));
  $stmt = $pdo->prepare("SELECT product_id, name, price FROM products WHERE product_id IN ($placeholders)");
  $stmt->execute(array_keys($items));
  $products = [];
  foreach ($stmt->fetchAll() as $p) $products[(int) $p['product_id']] = $p;
  return $products;
}

$order = [
  'first_name' => text_field($data, 'first_name'),
  'last_name' => text_field($data, 'last_name'),
  'email' => strtolower(text_field($data, 'email')),
  'phone' => text_field($data, 'phone'),
  'street' => text_field($data, 'street'),
  'zip' => text_field($data, 'zip'),
  'city' => text_field($data, 'city'),
  'payment_method' => text_field($data, 'payment_method'),
];
if ($errors = order_errors($order, $data)) {
  json_response(['error' => implode(' ', $errors)], 422);
}

if (USE_PROCEDURES) {
  [$orderId, $total] = place_order_procedures($pdo, $userId, $order, $data);
  // Newsletter nur mit ausdrücklicher Zustimmung. Schon angemeldet: nichts tun.
  if (($data['newsletter'] ?? false) === true) {
    db_call($pdo, 'sp_newsletter_anmelden(?)', [$order['email']]);
  }
} else {
  [$orderId, $total] = place_order_sql($pdo, $userId, $order, $data);
}
json_response(['order_id' => $orderId, 'total' => $total], 201);
