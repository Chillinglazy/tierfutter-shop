-- Tierfutter-Shop – Stored Procedures (45 Prozeduren)
-- Die Abläufe des Shops als gespeicherte Prozeduren (Stored Procedures).
-- Zum Zeigen und Ausprobieren in MySQL Workbench (MySQL 8) bzw. MariaDB.
-- MySQL Workbench: Datei öffnen → Blitz-Symbol (ganzes Skript ausführen).
-- Zweimal ausführen schadet nicht (jede Prozedur wird zuerst gelöscht und neu angelegt).
-- Daten werden beim Anlegen nicht verändert; erst ein CALL ändert etwas.
--
-- WEBSITE: Ob PHP diese Prozeduren aufruft, steht in includes/config.local.php:
--   DB_PROCEDURES = true  → PHP ruft alles mit CALL auf (so läuft die Website bei alwaysdata)
--   fehlt / false         → Notlösung: PHP arbeitet mit normalen SQL-Befehlen
-- Die Prozeduren machen dasselbe wie die SQL-Befehle in PHP.
--
-- Online (alwaysdata, phpMyAdmin): die Datei 2_procedures-online.sql aus dem Upload-Paket nehmen.
-- Sie ist gleich, nur ohne den festen Datenbanknamen tierfutter_shop.
--
-- Voraussetzung: Datenbank tierfutter_shop mit schema.sql (oder allen update_*.sql).
-- Die Prozeduren tragen den Datenbanknamen (tierfutter_shop.sp_...), deshalb klappt das
-- Anlegen auch, wenn nur ein einzelner Block ausgeführt wird oder keine Datenbank gewählt ist.
-- Texte in den Parametern nutzen dieselbe Sortierung wie die Tabellen (utf8mb4_unicode_ci),
-- sonst meldet MySQL 8 "Illegal mix of collations".
-- Für die CALL-Beispiele vorher die Datenbank wählen: USE tierfutter_shop;

SET NAMES utf8mb4;
USE tierfutter_shop;

DROP PROCEDURE IF EXISTS tierfutter_shop.sp_produkte_filtern;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_benutzer_registrieren;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_login_protokollieren;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_anzeigen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_hinzufuegen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_entfernen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_bestellung_aufgeben;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_bestellungen_anzeigen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_ernaehrungsplan;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_umsatz_pro_produkt;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_benutzer_suchen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_passwort_aendern;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_benutzer_rolle;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_rolle_aendern;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_id;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_menge_aendern;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_menge_setzen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_warenkorb_leeren;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_gastbestellung_anlegen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_bestellposition_hinzufuegen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_bestellung_total_berechnen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_newsletter_anmelden;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_krankheiten_liste;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_kombinationshinweise;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_plan_speichern;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_plan_loeschen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_plaene_anzeigen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_faq_liste;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_anzahl_stunde;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_anfrage_anlegen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_meine;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_nachricht;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_liste;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_verlauf;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_status;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_ungelesen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_gelesen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_loeschen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_aufraeumen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_login_log_aufraeumen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_support_ip_leeren;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_passwort_reset_anlegen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_passwort_reset_anzahl;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_passwort_reset_einloesen;
DROP PROCEDURE IF EXISTS tierfutter_shop.sp_passwort_reset_aufraeumen;

DELIMITER $$

-- PRODUKTE: nach Tier und Futterart filtern (wie die Filter auf der Website).
-- NULL bei einem Parameter = nicht filtern.
-- Beispiel: CALL sp_produkte_filtern('Hund', NULL);
CREATE PROCEDURE tierfutter_shop.sp_produkte_filtern(IN p_animal VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_food_type VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  SELECT product_id, name, description, price, image_path, animal, food_type, special, taste,
         size, tag, color, tint, age_min, age_max, weight_min, weight_max
  FROM products
  WHERE (p_animal IS NULL OR animal = p_animal)
    AND (p_food_type IS NULL OR food_type = p_food_type)
  ORDER BY product_id;
END$$

-- REGISTRIERUNG: User und Warenkorb zusammen anlegen (alles oder nichts).
-- Das Passwort kommt bereits gehasht (wie in register.php mit password_hash()).
-- Beispiel: CALL sp_benutzer_registrieren('Test', 'test@beispiel.ch', '$2y$10$...', @neue_id); SELECT @neue_id;
CREATE PROCEDURE tierfutter_shop.sp_benutzer_registrieren(
  IN p_name VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_password_hash VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  OUT p_user_id INT UNSIGNED)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL; -- Fehler (z. B. E-Mail schon vorhanden) an den Aufrufer weitergeben
  END;

  START TRANSACTION;
  INSERT INTO users (name, email, password_hash) VALUES (TRIM(p_name), LOWER(TRIM(p_email)), p_password_hash);
  SET p_user_id = LAST_INSERT_ID();
  INSERT INTO carts (user_id) VALUES (p_user_id);
  COMMIT;
END$$

-- LOGIN-PROTOKOLL: erfolgreichen Login speichern (wie log_in() in config.php).
-- Fehlt der Warenkorb des Users, wird er dabei angelegt (jeder User hat genau einen).
-- Beispiel: CALL sp_login_protokollieren(1, '127.0.0.1');
CREATE PROCEDURE tierfutter_shop.sp_login_protokollieren(IN p_user_id INT UNSIGNED, IN p_ip VARCHAR(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  INSERT IGNORE INTO carts (user_id) VALUES (p_user_id);
  INSERT INTO login_log (user_id, ip_address) VALUES (p_user_id, p_ip);
END$$

-- WARENKORB ANZEIGEN: Positionen mit Preis und Zwischensumme eines Users.
-- Beispiel: CALL sp_warenkorb_anzeigen(1);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_anzeigen(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT p.product_id, p.name, p.price, ci.quantity, p.price * ci.quantity AS zwischensumme
  FROM carts c
  JOIN cart_items ci ON ci.cart_id = c.cart_id
  JOIN products p ON p.product_id = ci.product_id
  WHERE c.user_id = p_user_id
  ORDER BY p.name;
END$$

-- WARENKORB: Produkt hinzufügen. Ist es schon drin, wird die Menge erhöht (höchstens 99).
-- Beispiel: CALL sp_warenkorb_hinzufuegen(1, 3, 2);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_hinzufuegen(
  IN p_user_id INT UNSIGNED, IN p_product_id INT UNSIGNED, IN p_quantity INT)
BEGIN
  DECLARE v_cart_id INT UNSIGNED;

  IF p_quantity IS NULL OR p_quantity < 1 OR p_quantity > 99 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Die Menge muss zwischen 1 und 99 liegen.';
  END IF;

  SELECT cart_id INTO v_cart_id FROM carts WHERE user_id = p_user_id;
  IF v_cart_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Zu diesem User gibt es keinen Warenkorb.';
  END IF;

  INSERT INTO cart_items (cart_id, product_id, quantity)
  VALUES (v_cart_id, p_product_id, p_quantity)
  ON DUPLICATE KEY UPDATE quantity = LEAST(quantity + p_quantity, 99);
END$$

-- WARENKORB: Produkt entfernen.
-- Beispiel: CALL sp_warenkorb_entfernen(1, 3);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_entfernen(IN p_user_id INT UNSIGNED, IN p_product_id INT UNSIGNED)
BEGIN
  DELETE ci FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  WHERE c.user_id = p_user_id AND ci.product_id = p_product_id;
END$$

-- BESTELLEN: Warenkorb eines eingeloggten Users als Bestellung speichern (wie order.php).
-- In einer Transaktion: Warenkorb sperren, Total aus den aktuellen Preisen rechnen,
-- orders + order_items (Name und Preis als Kopie) speichern, Warenkorb leeren.
-- Beispiel:
--   CALL sp_bestellung_aufgeben(1, 'Max', 'Muster', 'max@beispiel.ch', '079 123 45 67',
--     'Hauptstrasse 1', '8213', 'Neunkirch', 'Rechnung', @bestellung);
--   SELECT @bestellung;
CREATE PROCEDURE tierfutter_shop.sp_bestellung_aufgeben(
  IN p_user_id INT UNSIGNED,
  IN p_first_name VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_last_name VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_phone VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_street VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_zip CHAR(4) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_city VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_payment_method VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  OUT p_order_id INT UNSIGNED)
BEGIN
  DECLARE v_total DECIMAL(8, 2);
  DECLARE v_positionen INT;

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;

  -- Positionen sperren (FOR UPDATE), damit niemand gleichzeitig den Warenkorb ändert
  SELECT COUNT(*), SUM(p.price * ci.quantity) INTO v_positionen, v_total
  FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  JOIN products p ON p.product_id = ci.product_id
  WHERE c.user_id = p_user_id
  FOR UPDATE;

  IF v_positionen = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Der Warenkorb ist leer.';
  END IF;

  INSERT INTO orders (user_id, first_name, last_name, email, phone, street, zip, city,
                      payment_method, total, terms_accepted_at, privacy_accepted_at)
  VALUES (p_user_id, p_first_name, p_last_name, LOWER(p_email), p_phone, p_street, p_zip, p_city,
          p_payment_method, v_total, NOW(), NOW());
  SET p_order_id = LAST_INSERT_ID();

  INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity)
  SELECT p_order_id, p.product_id, p.name, p.price, ci.quantity
  FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  JOIN products p ON p.product_id = ci.product_id
  WHERE c.user_id = p_user_id;

  DELETE ci FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  WHERE c.user_id = p_user_id;

  COMMIT;
END$$

-- MEINE BESTELLUNGEN: alle Bestellungen eines Users mit Positionen, neueste zuerst.
-- Beispiel: CALL sp_bestellungen_anzeigen(1);
CREATE PROCEDURE tierfutter_shop.sp_bestellungen_anzeigen(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT o.order_id, o.ordered_at, o.total, o.payment_method,
         oi.product_name, oi.quantity, oi.unit_price
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.user_id = p_user_id
  ORDER BY o.ordered_at DESC, o.order_id DESC, oi.product_name, oi.product_id;
END$$

-- ERNÄHRUNGSPLAN: Schritte und passende Produkte für eine Krankheit und ein Tier.
-- Gibt zwei Ergebnisse zurück: zuerst die Schritte, dann die Produkte.
-- Beispiel: CALL sp_ernaehrungsplan(1, 'Hund');
CREATE PROCEDURE tierfutter_shop.sp_ernaehrungsplan(IN p_condition_id INT UNSIGNED, IN p_animal VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  SELECT c.name AS krankheit, s.label, s.text
  FROM conditions c
  JOIN plan_steps s ON s.condition_id = c.condition_id
  WHERE c.condition_id = p_condition_id AND (s.animal IS NULL OR s.animal = p_animal)
  ORDER BY s.sort_order, s.step_id;

  SELECT p.product_id, p.name, p.price, p.special
  FROM product_conditions pc
  JOIN products p ON p.product_id = pc.product_id
  WHERE pc.condition_id = p_condition_id AND p.animal = p_animal
  ORDER BY p.special = 'Diät' DESC, p.product_id;
END$$

-- AUSWERTUNG: verkaufte Menge und Umsatz pro Produkt (für den Admin).
-- Beispiel: CALL sp_umsatz_pro_produkt();
CREATE PROCEDURE tierfutter_shop.sp_umsatz_pro_produkt()
BEGIN
  SELECT oi.product_id, oi.product_name,
         SUM(oi.quantity) AS verkaufte_menge,
         SUM(oi.quantity * oi.unit_price) AS umsatz
  FROM order_items oi
  GROUP BY oi.product_id, oi.product_name
  ORDER BY umsatz DESC;
END$$

-- ================================================================
-- WEITERE PROZEDUREN FÜR DIE WEBSITE
-- Diese braucht PHP zusätzlich, wenn in config.local.php DB_PROCEDURES = true steht
-- (z. B. bei alwaysdata). Dann ruft die Website alle Abläufe mit CALL auf.
-- ================================================================

-- BENUTZER SUCHEN: Login, Admin-Login und Prüfung "E-Mail schon registriert?".
-- Beispiel: CALL sp_benutzer_suchen('test@beispiel.ch');
CREATE PROCEDURE tierfutter_shop.sp_benutzer_suchen(IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  SELECT user_id, name, password_hash
  FROM users
  WHERE email = LOWER(TRIM(p_email));
END$$

-- PASSWORT-HASH ERSETZEN (wenn PHP einen neueren Hash-Standard verwendet).
-- Erwartet den HASH, nicht das Passwort selbst. Im SQL-Editor der Website (admin.html) darf man
-- das neue Passwort im Klartext eingeben: Der Server macht daraus zuerst den Hash.
-- In Workbench/phpMyAdmin dagegen nie Klartext eintragen, sonst klappt der Login nicht mehr.
-- Beispiel: CALL sp_passwort_aendern(1, '$2y$10$...');
CREATE PROCEDURE tierfutter_shop.sp_passwort_aendern(IN p_user_id INT UNSIGNED, IN p_password_hash VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  UPDATE users SET password_hash = p_password_hash WHERE user_id = p_user_id;
END$$

-- ROLLE EINES USERS (kunde oder admin), wird bei jeder Admin-Anfrage frisch gelesen.
-- Beispiel: CALL sp_benutzer_rolle(1);
CREATE PROCEDURE tierfutter_shop.sp_benutzer_rolle(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT role FROM users WHERE user_id = p_user_id;
END$$

-- ROLLE ÄNDERN: Kunde zum Admin machen oder umgekehrt. Erlaubt sind nur 'kunde' und 'admin'.
-- Der letzte Admin kann nicht zum Kunden werden, sonst kommt niemand mehr in den Admin-Bereich.
-- Danach muss sich der User neu im Admin-Bereich anmelden. Zeigt den User mit der neuen Rolle.
-- Beispiel: CALL sp_rolle_aendern(2, 'admin');
CREATE PROCEDURE tierfutter_shop.sp_rolle_aendern(IN p_user_id INT UNSIGNED, IN p_role VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  DECLARE v_old VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL;
  DECLARE v_new VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT LOWER(TRIM(p_role));

  IF v_new IS NULL OR v_new NOT IN ('kunde', 'admin') THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Die Rolle muss kunde oder admin sein.';
  END IF;

  SELECT MAX(role) INTO v_old FROM users WHERE user_id = p_user_id;
  IF v_old IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Einen User mit dieser Nummer gibt es nicht.';
  END IF;

  IF v_old = 'admin' AND v_new = 'kunde' AND (SELECT COUNT(*) FROM users WHERE role = 'admin') <= 1 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Der letzte Admin kann nicht zum Kunden werden.';
  END IF;

  UPDATE users SET role = v_new WHERE user_id = p_user_id;
  SELECT user_id, name, email, role FROM users WHERE user_id = p_user_id;
END$$

-- WARENKORB-NUMMER eines Users (leer, wenn der User gelöscht wurde).
-- Beispiel: CALL sp_warenkorb_id(1);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_id(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT cart_id FROM carts WHERE user_id = p_user_id;
END$$

-- WARENKORB: Menge um p_delta ändern (+1 / -1). Bei 0 oder weniger wird das Produkt entfernt.
-- Beispiel: CALL sp_warenkorb_menge_aendern(1, 3, -1);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_menge_aendern(
  IN p_user_id INT UNSIGNED, IN p_product_id INT UNSIGNED, IN p_delta INT)
BEGIN
  DECLARE v_cart_id INT UNSIGNED;
  DECLARE v_menge INT;

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  -- Zeile sperren, damit gleichzeitige Klicks sich nicht überschreiben
  SELECT ci.cart_id, ci.quantity INTO v_cart_id, v_menge
  FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  WHERE c.user_id = p_user_id AND ci.product_id = p_product_id
  FOR UPDATE;

  IF v_cart_id IS NOT NULL THEN
    IF v_menge + p_delta <= 0 THEN
      DELETE FROM cart_items WHERE cart_id = v_cart_id AND product_id = p_product_id;
    ELSE
      UPDATE cart_items SET quantity = LEAST(v_menge + p_delta, 99)
      WHERE cart_id = v_cart_id AND product_id = p_product_id;
    END IF;
  END IF;
  COMMIT;
END$$

-- WARENKORB: Menge direkt setzen (Zahl im Warenkorb eingetippt), 1 bis 99.
-- Nur für Produkte, die schon im Warenkorb liegen; sonst passiert nichts.
-- Beispiel: CALL sp_warenkorb_menge_setzen(1, 3, 12);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_menge_setzen(
  IN p_user_id INT UNSIGNED, IN p_product_id INT UNSIGNED, IN p_quantity INT)
BEGIN
  IF p_quantity IS NULL OR p_quantity < 1 OR p_quantity > 99 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Die Menge muss zwischen 1 und 99 liegen.';
  END IF;

  UPDATE cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  SET ci.quantity = p_quantity
  WHERE c.user_id = p_user_id AND ci.product_id = p_product_id;
END$$

-- WARENKORB: alle Produkte entfernen ("Warenkorb leeren"). Der Warenkorb selbst bleibt.
-- Beispiel: CALL sp_warenkorb_leeren(1);
CREATE PROCEDURE tierfutter_shop.sp_warenkorb_leeren(IN p_user_id INT UNSIGNED)
BEGIN
  DELETE ci FROM cart_items ci
  JOIN carts c ON c.cart_id = ci.cart_id
  WHERE c.user_id = p_user_id;
END$$

-- GASTBESTELLUNG: Kopf der Bestellung ohne User anlegen. Total ist zuerst 0,
-- danach Positionen mit sp_bestellposition_hinzufuegen und Total mit sp_bestellung_total_berechnen.
-- PHP ruft alle drei in einer Transaktion auf.
-- Beispiel: CALL sp_gastbestellung_anlegen('Max', 'Muster', 'max@beispiel.ch', '079 123 45 67',
--   'Hauptstrasse 1', '8213', 'Neunkirch', 'TWINT', @bestellung);
CREATE PROCEDURE tierfutter_shop.sp_gastbestellung_anlegen(
  IN p_first_name VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_last_name VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_phone VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_street VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_zip CHAR(4) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_city VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_payment_method VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  OUT p_order_id INT UNSIGNED)
BEGIN
  INSERT INTO orders (user_id, first_name, last_name, email, phone, street, zip, city,
                      payment_method, total, terms_accepted_at, privacy_accepted_at)
  VALUES (NULL, p_first_name, p_last_name, LOWER(p_email), p_phone, p_street, p_zip, p_city,
          p_payment_method, 0, NOW(), NOW());
  SET p_order_id = LAST_INSERT_ID();
END$$

-- BESTELLPOSITION: Produkt mit aktuellem Namen und Preis aus products in die Bestellung kopieren.
-- Gibt es das Produkt nicht, passiert nichts.
-- Beispiel: CALL sp_bestellposition_hinzufuegen(@bestellung, 3, 2);
CREATE PROCEDURE tierfutter_shop.sp_bestellposition_hinzufuegen(
  IN p_order_id INT UNSIGNED, IN p_product_id INT UNSIGNED, IN p_quantity INT)
BEGIN
  INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity)
  SELECT p_order_id, product_id, name, price, p_quantity
  FROM products
  WHERE product_id = p_product_id;
END$$

-- TOTAL einer Bestellung aus den Positionen rechnen, speichern und anzeigen.
-- Beispiel: CALL sp_bestellung_total_berechnen(@bestellung);
CREATE PROCEDURE tierfutter_shop.sp_bestellung_total_berechnen(IN p_order_id INT UNSIGNED)
BEGIN
  UPDATE orders
  SET total = (SELECT COALESCE(SUM(unit_price * quantity), 0) FROM order_items WHERE order_id = p_order_id)
  WHERE order_id = p_order_id;

  SELECT o.total, (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.order_id) AS positionen
  FROM orders o
  WHERE o.order_id = p_order_id;
END$$

-- NEWSLETTER: E-Mail eintragen (schon angemeldet: nichts tun).
-- Beispiel: CALL sp_newsletter_anmelden('max@beispiel.ch');
CREATE PROCEDURE tierfutter_shop.sp_newsletter_anmelden(IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  INSERT IGNORE INTO newsletter (email) VALUES (LOWER(TRIM(p_email)));
END$$

-- ERNÄHRUNGSPLAN: alle Krankheiten/Kategorien für die Auswahl-Kacheln.
-- Beispiel: CALL sp_krankheiten_liste();
CREATE PROCEDURE tierfutter_shop.sp_krankheiten_liste()
BEGIN
  SELECT condition_id, name, icon, goal
  FROM conditions
  ORDER BY sort_order, name;
END$$

-- ERNÄHRUNGSPLAN: Hinweise für Kombinationen der gewählten Krankheiten.
-- p_ids ist eine Liste mit Komma, z. B. '1,4'.
-- Beispiel: CALL sp_kombinationshinweise('1,4');
CREATE PROCEDURE tierfutter_shop.sp_kombinationshinweise(IN p_ids VARCHAR(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  SELECT a.name AS name_a, b.name AS name_b, n.note
  FROM combination_notes n
  JOIN conditions a ON a.condition_id = n.condition_a
  JOIN conditions b ON b.condition_id = n.condition_b
  WHERE FIND_IN_SET(n.condition_a, p_ids) > 0 AND FIND_IN_SET(n.condition_b, p_ids) > 0
  ORDER BY a.sort_order, b.sort_order;
END$$

-- MEINE PLÄNE: Plan mit seinen Krankheiten speichern (alles oder nichts).
-- p_ids ist eine Liste mit Komma, z. B. '1,4'. Unbekannte IDs werden übersprungen.
-- Beispiel: CALL sp_plan_speichern(1, 'Hund', 'Bello', '1,4', @plan); SELECT @plan;
CREATE PROCEDURE tierfutter_shop.sp_plan_speichern(
  IN p_user_id INT UNSIGNED, IN p_animal VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_pet_name VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_ids VARCHAR(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  OUT p_plan_id INT UNSIGNED)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  INSERT INTO saved_plans (user_id, animal, pet_name) VALUES (p_user_id, p_animal, NULLIF(TRIM(p_pet_name), ''));
  SET p_plan_id = LAST_INSERT_ID();
  INSERT INTO saved_plan_conditions (plan_id, condition_id)
  SELECT p_plan_id, condition_id FROM conditions WHERE FIND_IN_SET(condition_id, p_ids) > 0;
  COMMIT;
END$$

-- MEINE PLÄNE: eigenen Plan löschen (die Krankheiten werden per CASCADE mitgelöscht).
-- Beispiel: CALL sp_plan_loeschen(3, 1);
CREATE PROCEDURE tierfutter_shop.sp_plan_loeschen(IN p_plan_id INT UNSIGNED, IN p_user_id INT UNSIGNED)
BEGIN
  DELETE FROM saved_plans WHERE plan_id = p_plan_id AND user_id = p_user_id;
END$$

-- MEINE PLÄNE: alle Pläne eines Users mit ihren Krankheiten, neueste zuerst.
-- Beispiel: CALL sp_plaene_anzeigen(1);
CREATE PROCEDURE tierfutter_shop.sp_plaene_anzeigen(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT sp.plan_id, sp.animal, sp.pet_name, sp.created_at, c.condition_id, c.name, c.icon
  FROM saved_plans sp
  JOIN saved_plan_conditions spc ON spc.plan_id = sp.plan_id
  JOIN conditions c ON c.condition_id = spc.condition_id
  WHERE sp.user_id = p_user_id
  ORDER BY sp.created_at DESC, sp.plan_id DESC, c.sort_order;
END$$

-- SUPPORT: häufige Fragen (nur sichtbare), in der festgelegten Reihenfolge.
-- Beispiel: CALL sp_faq_liste();
CREATE PROCEDURE tierfutter_shop.sp_faq_liste()
BEGIN
  SELECT faq_id, question, answer
  FROM faq
  WHERE visible = 1
  ORDER BY sort_order, faq_id;
END$$

-- SUPPORT: Anzahl Anfragen der letzten Stunde (Schutz gegen Spam).
-- Angemeldet (p_user_id gesetzt): nur die Anfragen dieses Kontos, die IP zählt nicht (eine Schulklasse
-- teilt sich eine IP). Gast (p_user_id NULL): nur Gast-Anfragen von derselben IP-Adresse.
-- Beispiel: CALL sp_support_anzahl_stunde(NULL, '127.0.0.1');
CREATE PROCEDURE tierfutter_shop.sp_support_anzahl_stunde(IN p_user_id INT UNSIGNED, IN p_ip VARCHAR(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  IF p_user_id IS NULL THEN
    SELECT COUNT(*) AS anzahl FROM support_tickets
    WHERE created_at > NOW() - INTERVAL 1 HOUR AND user_id IS NULL AND ip_address = p_ip;
  ELSE
    SELECT COUNT(*) AS anzahl FROM support_tickets
    WHERE created_at > NOW() - INTERVAL 1 HOUR AND user_id = p_user_id;
  END IF;
END$$

-- SUPPORT: neue Anfrage mit der ersten Nachricht anlegen (Transaktion).
-- p_user_id NULL = Gast. Die Bestellung muss zum User gehören, sonst Fehler.
-- Beispiel: CALL sp_support_anfrage_anlegen(1, NULL, 'Max', 'max@beispiel.ch', 'Produkt', 'Frage', 'Hallo …', '127.0.0.1', @ticket); SELECT @ticket;
CREATE PROCEDURE tierfutter_shop.sp_support_anfrage_anlegen(
  IN p_user_id INT UNSIGNED, IN p_order_id INT UNSIGNED,
  IN p_name VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_email VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_category VARCHAR(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_subject VARCHAR(120) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_message TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_ip VARCHAR(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  OUT p_ticket_id INT UNSIGNED)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  IF p_order_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM orders WHERE order_id = p_order_id AND user_id = p_user_id
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Diese Bestellung gehört nicht zu deinem Konto.';
  END IF;

  START TRANSACTION;
  INSERT INTO support_tickets (user_id, order_id, name, email, category, subject, ip_address)
  VALUES (p_user_id, p_order_id, p_name, p_email, p_category, p_subject, p_ip);
  SET p_ticket_id = LAST_INSERT_ID();
  INSERT INTO support_messages (ticket_id, sender, author_id, message)
  VALUES (p_ticket_id, 'kunde', p_user_id, p_message);
  COMMIT;
END$$

-- SUPPORT: Meine Anfragen – alle Anfragen eines Users mit ihren Nachrichten
-- (eine Zeile pro Nachricht), neueste Anfrage zuerst.
-- Höchstens 1000 Nachrichten (SUPPORT_LISTE_MAX_NACHRICHTEN in includes/support.php): Schutz vor Absturz.
-- Beispiel: CALL sp_support_meine(1);
CREATE PROCEDURE tierfutter_shop.sp_support_meine(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT t.ticket_id, t.order_id, t.category, t.subject, t.status, t.customer_unread, t.created_at, t.updated_at,
         m.message_id, m.sender, m.message, m.created_at AS message_at
  FROM support_tickets t
  JOIN support_messages m ON m.ticket_id = t.ticket_id
  WHERE t.user_id = p_user_id
  ORDER BY t.updated_at DESC, t.ticket_id DESC, m.created_at, m.message_id
  LIMIT 1000;
END$$

-- SUPPORT: Nachricht zu einer Anfrage schreiben.
-- p_sender 'kunde': nur zur eigenen Anfrage; eine erledigte Anfrage wird wieder 'offen'.
-- p_sender 'support': Antwort eines Admins; eine offene Anfrage wird 'in Bearbeitung'.
-- customer_unread: nach einer Support-Antwort 1 (Zahl beim Kunden), nach einer Kunden-Nachricht 0.
-- Beispiel: CALL sp_support_nachricht(1, 2, 'support', 'Danke für deine Nachricht …');
CREATE PROCEDURE tierfutter_shop.sp_support_nachricht(
  IN p_ticket_id INT UNSIGNED, IN p_user_id INT UNSIGNED,
  IN p_sender VARCHAR(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
  IN p_message TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  DECLARE v_owner INT UNSIGNED;
  DECLARE v_found INT DEFAULT 0;

  SELECT COUNT(*), MAX(user_id) INTO v_found, v_owner FROM support_tickets WHERE ticket_id = p_ticket_id;
  IF v_found = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Diese Anfrage gibt es nicht.';
  END IF;
  IF p_sender = 'kunde' AND (v_owner IS NULL OR v_owner <> p_user_id) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Diese Anfrage gehört nicht zu deinem Konto.';
  END IF;
  IF p_sender NOT IN ('kunde', 'support') THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Absender muss kunde oder support sein.';
  END IF;

  INSERT INTO support_messages (ticket_id, sender, author_id, message)
  VALUES (p_ticket_id, p_sender, p_user_id, p_message);
  UPDATE support_tickets
  SET updated_at = NOW(),
      customer_unread = (p_sender = 'support'),
      status = CASE
        WHEN p_sender = 'kunde' AND status = 'erledigt' THEN 'offen'
        WHEN p_sender = 'support' AND status = 'offen' THEN 'in Bearbeitung'
        ELSE status END
  WHERE ticket_id = p_ticket_id;
END$$

-- SUPPORT: Anzahl eigener Anfragen mit ungelesener Support-Antwort (Zahl im Header).
-- Beispiel: CALL sp_support_ungelesen(1);
CREATE PROCEDURE tierfutter_shop.sp_support_ungelesen(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT COUNT(*) AS anzahl FROM support_tickets WHERE user_id = p_user_id AND customer_unread = 1;
END$$

-- SUPPORT: Der Kunde hat "Meine Anfragen" geöffnet → alle eigenen Antworten gelten als gelesen.
-- Beispiel: CALL sp_support_gelesen(1);
CREATE PROCEDURE tierfutter_shop.sp_support_gelesen(IN p_user_id INT UNSIGNED)
BEGIN
  UPDATE support_tickets SET customer_unread = 0 WHERE user_id = p_user_id AND customer_unread = 1;
END$$

-- SUPPORT (Admin): eine Anfrage mit allen Nachrichten löschen (support_messages per ON DELETE CASCADE).
-- Gibt die Anzahl gelöschter Anfragen zurück (0 = gab es nicht).
-- Beispiel: CALL sp_support_loeschen(3);
CREATE PROCEDURE tierfutter_shop.sp_support_loeschen(IN p_ticket_id INT UNSIGNED)
BEGIN
  DELETE FROM support_tickets WHERE ticket_id = p_ticket_id;
  SELECT ROW_COUNT() AS geloescht;
END$$

-- SUPPORT (Datenschutz): erledigte Anfragen löschen, die seit p_monate Monaten nicht mehr geändert wurden.
-- Die Website ruft sie mit 12 auf (SUPPORT_AUFBEWAHRUNG_MONATE in includes/support.php).
-- Beispiel: CALL sp_support_aufraeumen(12);
CREATE PROCEDURE tierfutter_shop.sp_support_aufraeumen(IN p_monate INT UNSIGNED)
BEGIN
  DELETE FROM support_tickets
  WHERE status = 'erledigt' AND updated_at < NOW() - INTERVAL p_monate MONTH;
  SELECT ROW_COUNT() AS geloescht;
END$$

-- DATENSCHUTZ: Login-Einträge (Zeitpunkt + IP) löschen, die älter als p_monate Monate sind.
-- Die Website ruft sie bei jedem Login mit 6 auf (LOGIN_LOG_AUFBEWAHRUNG_MONATE in includes/config.php).
-- Beispiel: CALL sp_login_log_aufraeumen(6);
CREATE PROCEDURE tierfutter_shop.sp_login_log_aufraeumen(IN p_monate INT UNSIGNED)
BEGIN
  DELETE FROM login_log WHERE login_at < NOW() - INTERVAL p_monate MONTH;
  SELECT ROW_COUNT() AS geloescht;
END$$

-- DATENSCHUTZ: IP-Adresse von Support-Anfragen leeren, die älter als p_tage Tage sind
-- (sie dient nur der Spam-Grenze von 5 Anfragen pro Stunde). Die Anfrage selbst bleibt.
-- Die Website ruft sie mit 1 auf (SUPPORT_IP_AUFBEWAHRUNG_TAGE in includes/config.php).
-- Beispiel: CALL sp_support_ip_leeren(1);
CREATE PROCEDURE tierfutter_shop.sp_support_ip_leeren(IN p_tage INT UNSIGNED)
BEGIN
  UPDATE support_tickets SET ip_address = NULL
  WHERE ip_address IS NOT NULL AND created_at < NOW() - INTERVAL p_tage DAY;
  SELECT ROW_COUNT() AS geleert;
END$$

-- PASSWORT VERGESSEN: Einmal-Link anlegen. p_token_hash = SHA-256 des Schlüssels aus der E-Mail.
-- Abgelaufene Links dieses Users werden dabei gelöscht. Gültig p_minuten (Website: 60).
-- Beispiel: CALL sp_passwort_reset_anlegen(1, SHA2('test', 256), 60);
CREATE PROCEDURE tierfutter_shop.sp_passwort_reset_anlegen(IN p_user_id INT UNSIGNED, IN p_token_hash CHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_minuten INT UNSIGNED)
BEGIN
  DELETE FROM password_resets WHERE user_id = p_user_id AND expires_at < NOW();
  INSERT INTO password_resets (user_id, token_hash, expires_at)
  VALUES (p_user_id, p_token_hash, NOW() + INTERVAL p_minuten MINUTE);
END$$

-- PASSWORT VERGESSEN: Wie viele Links hat dieser User in der letzten Stunde angefordert? (Spam-Grenze)
-- Beispiel: CALL sp_passwort_reset_anzahl(1);
CREATE PROCEDURE tierfutter_shop.sp_passwort_reset_anzahl(IN p_user_id INT UNSIGNED)
BEGIN
  SELECT COUNT(*) AS anzahl FROM password_resets
  WHERE user_id = p_user_id AND created_at > NOW() - INTERVAL 1 HOUR;
END$$

-- PASSWORT VERGESSEN: Link einlösen. Ist der Schlüssel gültig und nicht abgelaufen, wird das Passwort
-- gesetzt (p_hash = password_hash aus PHP) und alle Links des Users werden gelöscht (nur einmal nutzbar).
-- Ergebnis: user_id und email, oder keine Zeile, wenn der Link ungültig/abgelaufen ist.
-- Beispiel: CALL sp_passwort_reset_einloesen(SHA2('test', 256), '$2y$10$...');
CREATE PROCEDURE tierfutter_shop.sp_passwort_reset_einloesen(IN p_token_hash CHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci, IN p_hash VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  DECLARE v_user_id INT UNSIGNED DEFAULT NULL;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  -- MAX(): immer genau eine Zeile (NULL = kein gültiger Link), keine Warnung „No data“
  SELECT MAX(user_id) INTO v_user_id FROM password_resets
  WHERE token_hash = p_token_hash AND expires_at > NOW()
  FOR UPDATE;
  IF v_user_id IS NOT NULL THEN
    UPDATE users SET password_hash = p_hash WHERE user_id = v_user_id;
    DELETE FROM password_resets WHERE user_id = v_user_id;
  END IF;
  COMMIT;
  SELECT user_id, email FROM users WHERE user_id = v_user_id;
END$$

-- DATENSCHUTZ: abgelaufene Passwort-Links löschen (läuft mit privacy_cleanup()).
-- Beispiel: CALL sp_passwort_reset_aufraeumen();
CREATE PROCEDURE tierfutter_shop.sp_passwort_reset_aufraeumen()
BEGIN
  DELETE FROM password_resets WHERE expires_at < NOW();
  SELECT ROW_COUNT() AS geloescht;
END$$

-- SUPPORT (Admin): Liste der Anfragen mit Anzahl Nachrichten. p_status NULL = alle.
-- Offene zuerst, dann die zuletzt geänderten.
-- Beispiel: CALL sp_support_liste('offen');
CREATE PROCEDURE tierfutter_shop.sp_support_liste(IN p_status VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  SELECT t.ticket_id, t.user_id, t.order_id, t.name, t.email, t.category, t.subject, t.status,
         t.created_at, t.updated_at, COUNT(m.message_id) AS messages,
         SUBSTRING_INDEX(GROUP_CONCAT(m.sender ORDER BY m.created_at DESC, m.message_id DESC), ',', 1) AS last_sender
  FROM support_tickets t
  LEFT JOIN support_messages m ON m.ticket_id = t.ticket_id
  WHERE p_status IS NULL OR t.status = p_status
  GROUP BY t.ticket_id, t.user_id, t.order_id, t.name, t.email, t.category, t.subject, t.status, t.created_at, t.updated_at
  ORDER BY FIELD(t.status, 'offen', 'in Bearbeitung', 'erledigt'), t.updated_at DESC, t.ticket_id DESC;
END$$

-- SUPPORT (Admin): eine Anfrage mit allen Nachrichten (2 Ergebnisse: Anfrage, Nachrichten).
-- Beispiel: CALL sp_support_verlauf(1);
CREATE PROCEDURE tierfutter_shop.sp_support_verlauf(IN p_ticket_id INT UNSIGNED)
BEGIN
  SELECT ticket_id, user_id, order_id, name, email, category, subject, status, created_at, updated_at
  FROM support_tickets
  WHERE ticket_id = p_ticket_id;

  SELECT m.message_id, m.sender, m.message, m.created_at, u.name AS author
  FROM support_messages m
  LEFT JOIN users u ON u.user_id = m.author_id
  WHERE m.ticket_id = p_ticket_id
  ORDER BY m.created_at, m.message_id;
END$$

-- SUPPORT (Admin): Status setzen ('offen', 'in Bearbeitung', 'erledigt').
-- Beispiel: CALL sp_support_status(1, 'erledigt');
CREATE PROCEDURE tierfutter_shop.sp_support_status(IN p_ticket_id INT UNSIGNED, IN p_status VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci)
BEGIN
  IF p_status NOT IN ('offen', 'in Bearbeitung', 'erledigt') THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Status muss offen, in Bearbeitung oder erledigt sein.';
  END IF;
  UPDATE support_tickets SET status = p_status, updated_at = NOW() WHERE ticket_id = p_ticket_id;
  IF ROW_COUNT() = 0 AND NOT EXISTS (SELECT 1 FROM support_tickets WHERE ticket_id = p_ticket_id) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Diese Anfrage gibt es nicht.';
  END IF;
END$$

DELIMITER ;

-- KONTROLLE: Liste aller Prozeduren dieser Datenbank
SELECT ROUTINE_NAME AS prozedur
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE() AND ROUTINE_TYPE = 'PROCEDURE'
ORDER BY ROUTINE_NAME;
