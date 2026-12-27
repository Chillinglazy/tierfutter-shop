-- Tierfutter-Shop – Datenbankschema (MySQL / MariaDB)
-- Import in phpMyAdmin: Haus-Symbol → Importieren → schema.sql auswählen → Importieren.
-- ACHTUNG: Vorhandene Tabellen mit denselben Namen werden gelöscht.

-- Zeichensatz der Verbindung: utf8mb4, sonst werden Symbole (Emojis) zu "?".
SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS tierfutter_shop
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE tierfutter_shop;

-- Reihenfolge egal, weil die Fremdschlüssel-Prüfung kurz ausgeschaltet ist.
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS faq;
DROP TABLE IF EXISTS support_messages;
DROP TABLE IF EXISTS support_tickets;
DROP TABLE IF EXISTS saved_plan_conditions;
DROP TABLE IF EXISTS saved_plans;
DROP TABLE IF EXISTS combination_notes;
DROP TABLE IF EXISTS product_conditions;
DROP TABLE IF EXISTS plan_steps;
DROP TABLE IF EXISTS conditions;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS newsletter;
DROP TABLE IF EXISTS cart_items;
DROP TABLE IF EXISTS carts;
DROP TABLE IF EXISTS password_resets;
DROP TABLE IF EXISTS login_log;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

-- BENUTZER: Registrierung und Login. Passwort nur als Hash.
CREATE TABLE users (
  user_id       INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name          VARCHAR(100) NOT NULL,
  email         VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('kunde', 'admin') NOT NULL DEFAULT 'kunde', -- admin: Datenbankverwaltung (admin.html)
  registered_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_users_email (email),
  CONSTRAINT chk_users_email CHECK (email LIKE '%_@_%._%'),
  CONSTRAINT chk_users_name  CHECK (CHAR_LENGTH(TRIM(name)) > 0)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- LOGIN-PROTOKOLL: users 1 : N login_log
CREATE TABLE login_log (
  log_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    INT UNSIGNED NOT NULL,
  login_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ip_address VARCHAR(45)  NULL, -- 45 Zeichen reichen auch für IPv6
  PRIMARY KEY (log_id),
  KEY idx_login_log_user (user_id),
  KEY idx_login_log_at (login_at), -- Löschfrist: alte Einträge finden, ohne die ganze Tabelle zu lesen
  CONSTRAINT fk_login_log_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- PASSWORT VERGESSEN: users 1 : N password_resets
-- Einmal-Links zum Zurücksetzen. Gespeichert wird nur der SHA-256-Fingerabdruck des Schlüssels
-- (wer die Datenbank sieht, kann damit kein Passwort ändern). Gilt 60 Minuten, nach Gebrauch gelöscht.
CREATE TABLE password_resets (
  reset_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    INT UNSIGNED NOT NULL,
  token_hash CHAR(64)     NOT NULL,
  expires_at DATETIME     NOT NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (reset_id),
  UNIQUE KEY uq_password_resets_token (token_hash),
  KEY idx_password_resets_user (user_id),
  CONSTRAINT fk_password_resets_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- PRODUKTE: Einzige Quelle für die Website (products.php liefert sie an script.js).
-- animal, food_type, special und taste müssen genau wie die Auswahl
-- in den Filter-Dropdowns von index.html geschrieben sein.
CREATE TABLE products (
  product_id  INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100)  NOT NULL,
  description VARCHAR(255)  NULL,     -- Textzeile unter dem Namen
  price       DECIMAL(6, 2) NOT NULL,
  image_path  VARCHAR(255)  NULL,     -- NULL: Verpackung wird per CSS gezeichnet
  animal      VARCHAR(30)   NOT NULL, -- Hund, Katze
  food_type   VARCHAR(30)   NOT NULL, -- Trockenfutter, Nassfutter, Snacks
  special     VARCHAR(30)   NOT NULL, -- Getreidefrei, Sensitive, Senior, Diät
  taste       VARCHAR(30)   NOT NULL, -- Huhn, Lachs, Rind, Kräuter
  size        VARCHAR(30)   NOT NULL, -- Packungsgrösse, z. B. 2 kg
  tag         VARCHAR(50)   NULL,     -- Etikett oben links auf der Karte
  color       CHAR(7)       NOT NULL, -- Farbe der Verpackung, z. B. #587550
  tint        CHAR(7)       NOT NULL, -- Hintergrundfarbe der Karte
  age_min     DECIMAL(4, 1) NOT NULL, -- passendes Alter des Tiers in Jahren
  age_max     DECIMAL(4, 1) NOT NULL,
  weight_min  DECIMAL(5, 1) NOT NULL, -- passendes Gewicht des Tiers in kg
  weight_max  DECIMAL(5, 1) NOT NULL,
  PRIMARY KEY (product_id),
  CONSTRAINT chk_products_price  CHECK (price >= 0),
  CONSTRAINT chk_products_color  CHECK (color REGEXP '^#[0-9a-fA-F]{6}$'),
  CONSTRAINT chk_products_tint   CHECK (tint REGEXP '^#[0-9a-fA-F]{6}$'),
  CONSTRAINT chk_products_age    CHECK (age_min >= 0 AND age_min <= age_max),
  CONSTRAINT chk_products_weight CHECK (weight_min >= 0 AND weight_min <= weight_max)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- WARENKORB: users 1 : 1 carts (UNIQUE auf user_id)
CREATE TABLE carts (
  cart_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    INT UNSIGNED NOT NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (cart_id),
  UNIQUE KEY uq_carts_user (user_id),
  CONSTRAINT fk_carts_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- WARENKORB-POSITIONEN: carts N : M products
-- Jedes Produkt nur einmal pro Warenkorb, die Menge steht in quantity.
CREATE TABLE cart_items (
  cart_id    INT UNSIGNED NOT NULL,
  product_id INT UNSIGNED NOT NULL,
  quantity   INT          NOT NULL DEFAULT 1,
  PRIMARY KEY (cart_id, product_id),
  KEY idx_cart_items_product (product_id),
  CONSTRAINT chk_cart_items_quantity CHECK (quantity BETWEEN 1 AND 99),
  CONSTRAINT fk_cart_items_cart FOREIGN KEY (cart_id)
    REFERENCES carts (cart_id) ON DELETE CASCADE,
  CONSTRAINT fk_cart_items_product FOREIGN KEY (product_id)
    REFERENCES products (product_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- BESTELLUNGEN: users 1 : N orders
-- user_id ist NULL bei Gastbestellungen.
-- Ausnahme ON DELETE SET NULL: Wird ein Konto gelöscht, bleibt die Bestellung erhalten.
CREATE TABLE orders (
  order_id            INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  user_id             INT UNSIGNED  NULL,
  ordered_at          DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  first_name          VARCHAR(50)   NOT NULL,
  last_name           VARCHAR(50)   NOT NULL,
  email               VARCHAR(255)  NOT NULL,
  phone               VARCHAR(30)   NOT NULL,
  street              VARCHAR(100)  NOT NULL,
  zip                 CHAR(4)       NOT NULL, -- Schweizer PLZ
  city                VARCHAR(50)   NOT NULL,
  payment_method      VARCHAR(20)   NOT NULL, -- nur die Zahlungsart, keine Kartendaten
  total               DECIMAL(8, 2) NOT NULL,
  terms_accepted_at   DATETIME      NOT NULL, -- Nachweis: AGB akzeptiert
  privacy_accepted_at DATETIME      NOT NULL, -- Nachweis: Datenschutzerklärung akzeptiert
  PRIMARY KEY (order_id),
  KEY idx_orders_user (user_id),
  CONSTRAINT chk_orders_payment CHECK (payment_method IN ('Rechnung', 'TWINT', 'Kreditkarte')),
  CONSTRAINT chk_orders_zip     CHECK (zip REGEXP '^[1-9][0-9]{3}$'),
  CONSTRAINT chk_orders_email   CHECK (email LIKE '%_@_%._%'),
  CONSTRAINT chk_orders_total   CHECK (total >= 0),
  CONSTRAINT fk_orders_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- BESTELL-POSITIONEN: orders N : M products
-- Name und Preis werden kopiert, damit alte Bestellungen den Preis vom Bestelltag behalten.
-- Ausnahme ON DELETE RESTRICT: Ein bestelltes Produkt kann nicht gelöscht werden.
CREATE TABLE order_items (
  order_id     INT UNSIGNED  NOT NULL,
  product_id   INT UNSIGNED  NOT NULL,
  product_name VARCHAR(100)  NOT NULL,
  unit_price   DECIMAL(6, 2) NOT NULL,
  quantity     INT           NOT NULL,
  PRIMARY KEY (order_id, product_id),
  KEY idx_order_items_product (product_id),
  CONSTRAINT chk_order_items_quantity CHECK (quantity BETWEEN 1 AND 99),
  CONSTRAINT chk_order_items_price    CHECK (unit_price >= 0),
  CONSTRAINT fk_order_items_order FOREIGN KEY (order_id)
    REFERENCES orders (order_id) ON DELETE CASCADE,
  CONSTRAINT fk_order_items_product FOREIGN KEY (product_id)
    REFERENCES products (product_id) ON DELETE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- NEWSLETTER: Anmeldungen (auch von Gästen), jede E-Mail nur einmal.
CREATE TABLE newsletter (
  newsletter_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  email         VARCHAR(255) NOT NULL,
  subscribed_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (newsletter_id),
  UNIQUE KEY uq_newsletter_email (email),
  CONSTRAINT chk_newsletter_email CHECK (email LIKE '%_@_%._%')
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- PRODUKTE: Neue Produkte hier oder direkt in phpMyAdmin eintragen. ID 4 gibt es nicht.
INSERT INTO products
  (product_id, name, description, price, image_path, animal, food_type, special, taste, size, tag, color, tint, age_min, age_max, weight_min, weight_max)
VALUES
  (1, 'Huhn & Natur',       'Getreidefrei · 2 kg',      24.90, NULL, 'Hund',  'Trockenfutter', 'Getreidefrei', 'Huhn',  '2 kg',      'Liebling im Napf',       '#587550', '#edf1e7', 1, 8,  1, 90),
  (2, 'Feiner Lachs',       'Sensitive · 6 × 200 g',    18.90, NULL, 'Katze', 'Nassfutter',    'Sensitive',    'Lachs', '6 × 200 g', 'Für sensible Bäuche',    '#ca9c81', '#f5eee8', 1, 18, 1, 15),
  (3, 'Rind & Vital',       'Senior · 2 kg',            27.90, NULL, 'Hund',  'Trockenfutter', 'Senior',       'Rind',  '2 kg',      'Für die goldenen Jahre', '#869184', '#edf0eb', 7, 25, 1, 90),
  (5, 'Huhn & Sanft',       'Getreidefrei · 1.5 kg',    22.90, NULL, 'Katze', 'Trockenfutter', 'Getreidefrei', 'Huhn',  '1.5 kg',    'Kleine Feinschmecker',   '#94a873', '#f0f4e9', 1, 18, 1, 15),
  (6, 'Zarte Rindhäppchen', 'Sensitive · 150 g',         6.90, NULL, 'Hund',  'Snacks',        'Sensitive',    'Rind',  '150 g',     'Ein kleines Dankeschön', '#ba947c', '#f4ede6', 1, 20, 1, 90),
  (7, 'Lachs & Balance',    'Getreidefrei · 6 × 400 g', 29.90, NULL, 'Hund',  'Nassfutter',    'Getreidefrei', 'Lachs', '6 × 400 g', 'Abwechslung im Napf',    '#658377', '#eaf2ee', 1, 15, 1, 90),
  (8, 'Huhn & Geborgen',    'Senior · 6 × 200 g',       19.90, NULL, 'Katze', 'Nassfutter',    'Senior',       'Huhn',  '6 × 200 g', 'Sanft geniessen',        '#a2a581', '#f2f3e9', 7, 25, 1, 15);

-- ERNÄHRUNGSPLAN: Krankheiten/Kategorien, Plan-Schritte, passende Produkte,
-- Hinweise zu Kombinationen, gespeicherte Pläne (auch mit mehreren Krankheiten)
-- (gleich wie update_ernaehrungsplan.sql, dort für eine bestehende Datenbank)

-- KRANKHEITEN / KATEGORIEN für den Ernährungsplan
CREATE TABLE conditions (
  condition_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name         VARCHAR(60)  NOT NULL, -- Anzeige in der Auswahl, z. B. Übergewicht
  icon         VARCHAR(8)   NOT NULL DEFAULT '', -- Symbol auf der Auswahl-Kachel
  goal         VARCHAR(255) NOT NULL, -- Ziel des Plans
  sort_order   INT          NOT NULL DEFAULT 0,
  PRIMARY KEY (condition_id),
  UNIQUE KEY uq_conditions_name (name)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- PLAN-SCHRITTE: conditions 1 : N plan_steps
-- animal NULL = gilt für Hund und Katze, sonst nur für dieses Tier.
CREATE TABLE plan_steps (
  step_id      INT UNSIGNED NOT NULL AUTO_INCREMENT,
  condition_id INT UNSIGNED NOT NULL,
  animal       VARCHAR(30)  NULL,
  label        VARCHAR(30)  NOT NULL, -- z. B. Futter, Tagesablauf, Kontrolle, Wichtig
  text         VARCHAR(500) NOT NULL,
  sort_order   INT          NOT NULL DEFAULT 0,
  PRIMARY KEY (step_id),
  KEY idx_plan_steps_condition (condition_id),
  CONSTRAINT chk_plan_steps_animal CHECK (animal IS NULL OR animal IN ('Hund', 'Katze')),
  CONSTRAINT fk_plan_steps_condition FOREIGN KEY (condition_id)
    REFERENCES conditions (condition_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- PASSENDE PRODUKTE: products N : M conditions
CREATE TABLE product_conditions (
  product_id   INT UNSIGNED NOT NULL,
  condition_id INT UNSIGNED NOT NULL,
  PRIMARY KEY (product_id, condition_id),
  KEY idx_product_conditions_condition (condition_id),
  CONSTRAINT fk_product_conditions_product FOREIGN KEY (product_id)
    REFERENCES products (product_id) ON DELETE CASCADE,
  CONSTRAINT fk_product_conditions_condition FOREIGN KEY (condition_id)
    REFERENCES conditions (condition_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- KOMBINATIONEN: Hinweise, wenn zwei Krankheiten zusammen gewählt werden
-- (conditions N : M conditions). condition_a ist immer die kleinere ID.
CREATE TABLE combination_notes (
  condition_a INT UNSIGNED NOT NULL,
  condition_b INT UNSIGNED NOT NULL,
  note        VARCHAR(500) NOT NULL,
  PRIMARY KEY (condition_a, condition_b),
  KEY idx_combination_notes_b (condition_b),
  CONSTRAINT chk_combination_notes_order CHECK (condition_a < condition_b),
  CONSTRAINT fk_combination_notes_a FOREIGN KEY (condition_a)
    REFERENCES conditions (condition_id) ON DELETE CASCADE,
  CONSTRAINT fk_combination_notes_b FOREIGN KEY (condition_b)
    REFERENCES conditions (condition_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- GESPEICHERTE PLÄNE: users 1 : N saved_plans
-- Eingeloggte Kunden speichern ihre erstellten Pläne ("Meine Pläne").
-- Der Inhalt kommt immer aktuell aus plan_steps, gespeichert wird nur die Auswahl.
CREATE TABLE saved_plans (
  plan_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    INT UNSIGNED NOT NULL,
  animal     VARCHAR(30)  NOT NULL,
  pet_name   VARCHAR(40)  NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (plan_id),
  KEY idx_saved_plans_user (user_id),
  CONSTRAINT chk_saved_plans_animal CHECK (animal IN ('Hund', 'Katze')),
  CONSTRAINT fk_saved_plans_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- KRANKHEITEN EINES GESPEICHERTEN PLANS: saved_plans N : M conditions
-- Ein Tier kann mehrere Krankheiten haben.
CREATE TABLE saved_plan_conditions (
  plan_id      INT UNSIGNED NOT NULL,
  condition_id INT UNSIGNED NOT NULL,
  PRIMARY KEY (plan_id, condition_id),
  KEY idx_saved_plan_conditions_condition (condition_id),
  CONSTRAINT fk_saved_plan_conditions_plan FOREIGN KEY (plan_id)
    REFERENCES saved_plans (plan_id) ON DELETE CASCADE,
  CONSTRAINT fk_saved_plan_conditions_condition FOREIGN KEY (condition_id)
    REFERENCES conditions (condition_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- DIÄT-PRODUKTE: gleiches Format wie die übrigen Produkte, special = 'Diät'.
INSERT INTO products
  (product_id, name, description, price, image_path, animal, food_type, special, taste, size, tag, color, tint, age_min, age_max, weight_min, weight_max)
VALUES
  (9,  'Leicht & Fit',     'Diät · Gewichtsreduktion · 2 kg',     26.90, NULL, 'Hund',  'Trockenfutter', 'Diät', 'Huhn',  '2 kg',      'Schritt für Schritt leichter', '#7a9a6b', '#eef3ea', 1, 20, 1, 90),
  (10, 'Leicht & Fit',     'Diät · Gewichtsreduktion · 1.5 kg',   24.90, NULL, 'Katze', 'Trockenfutter', 'Diät', 'Huhn',  '1.5 kg',    'Schritt für Schritt leichter', '#8fa77e', '#f0f4eb', 1, 25, 1, 15),
  (11, 'Hypo Protein',     'Diät · hydrolysiertes Protein · 2 kg', 34.90, NULL, 'Hund',  'Trockenfutter', 'Diät', 'Lachs', '2 kg',      'Für empfindliche Haut',        '#6f8794', '#ebf0f2', 1, 20, 1, 90),
  (12, 'Hypo Protein',     'Diät · hydrolysiertes Protein · 1.5 kg', 31.90, NULL, 'Katze', 'Trockenfutter', 'Diät', 'Lachs', '1.5 kg',  'Für empfindliche Haut',        '#8399a3', '#eef2f4', 1, 25, 1, 15),
  (13, 'Sanfte Verdauung', 'Diät · leicht verdaulich · 6 × 400 g', 28.90, NULL, 'Hund',  'Nassfutter',    'Diät', 'Huhn',  '6 × 400 g', 'Wohltuend für den Bauch',      '#b49a6e', '#f5f0e6', 1, 20, 1, 90),
  (14, 'Sanfte Verdauung', 'Diät · leicht verdaulich · 6 × 200 g', 21.90, NULL, 'Katze', 'Nassfutter',    'Diät', 'Huhn',  '6 × 200 g', 'Wohltuend für den Bauch',      '#c2a97f', '#f6f2e9', 1, 25, 1, 15),
  (15, 'Nieren Balance',   'Diät · phosphorreduziert · 2 kg',     36.90, NULL, 'Hund',  'Trockenfutter', 'Diät', 'Huhn',  '2 kg',      'Sanft zu den Nieren',          '#8a7d96', '#f0edf3', 1, 25, 1, 90),
  (16, 'Nieren Balance',   'Diät · phosphorreduziert · 6 × 200 g', 23.90, NULL, 'Katze', 'Nassfutter',    'Diät', 'Rind',  '6 × 200 g', 'Sanft zu den Nieren',          '#9c8fa6', '#f2eff4', 1, 25, 1, 15),
  (17, 'Urinary Care',     'Diät · Harnwege · 6 × 400 g',         31.90, NULL, 'Hund',  'Nassfutter',    'Diät', 'Lachs', '6 × 400 g', 'Viel Flüssigkeit im Napf',     '#6c8fa0', '#eaf1f4', 1, 20, 1, 90),
  (18, 'Urinary Care',     'Diät · Harnwege · 6 × 200 g',         22.90, NULL, 'Katze', 'Nassfutter',    'Diät', 'Lachs', '6 × 200 g', 'Viel Flüssigkeit im Napf',     '#7f9fae', '#edf3f6', 1, 25, 1, 15),
  (19, 'Glyco Balance',    'Diät · Diabetes · 2 kg',              35.90, NULL, 'Hund',  'Trockenfutter', 'Diät', 'Rind',  '2 kg',      'Gleichmässig durch den Tag',   '#9a8a6a', '#f3f0e8', 1, 20, 1, 90),
  (20, 'Glyco Balance',    'Diät · kohlenhydratarm · 6 × 200 g',  23.90, NULL, 'Katze', 'Nassfutter',    'Diät', 'Huhn',  '6 × 200 g', 'Gleichmässig durch den Tag',   '#ab9b7a', '#f5f2ea', 1, 25, 1, 15),
  (21, 'Gelenk Aktiv',     'Diät · mit Omega-3 · 2 kg',           32.90, NULL, 'Hund',  'Trockenfutter', 'Diät', 'Lachs', '2 kg',      'Für jeden Schritt',            '#5f8a7a', '#e9f2ef', 1, 25, 1, 90),
  (22, 'Gelenk Aktiv',     'Diät · mit Omega-3 · 1.5 kg',         29.90, NULL, 'Katze', 'Trockenfutter', 'Diät', 'Lachs', '1.5 kg',    'Für jeden Schritt',            '#729b8b', '#ecf4f1', 1, 25, 1, 15);

-- KRANKHEITEN / KATEGORIEN
INSERT INTO conditions (condition_id, name, icon, goal, sort_order) VALUES
  (1, 'Übergewicht', '⚖️', 'Langsam Gewicht verlieren und ausreichend Nährstoffe erhalten.', 1),
  (2, 'Futtermittelallergie oder Unverträglichkeit', '🌾', 'Auslösende Bestandteile erkennen und vermeiden.', 2),
  (3, 'Magen-Darm-Erkrankungen', '🍲', 'Verdauung und ausreichende Nährstoffaufnahme unterstützen.', 3),
  (4, 'Chronische Nierenerkrankung', '🫘', 'Die Ernährung an die eingeschränkte Nierenfunktion anpassen.', 4),
  (5, 'Harnsteine oder Harnwegserkrankungen', '💧', 'Die Behandlung unterstützen und das Risiko weiterer Steine reduzieren.', 5),
  (6, 'Diabetes', '🩸', 'Möglichst gleichmässige Blutzuckerwerte unterstützen.', 6),
  (7, 'Gelenkprobleme / Arthrose', '🦴', 'Ein gesundes Körpergewicht halten und die Beweglichkeit unterstützen.', 7);

-- HINWEISE ZU KOMBINATIONEN (kleinere ID zuerst)
INSERT INTO combination_notes (condition_a, condition_b, note) VALUES
  (1, 2, 'Während einer Ausschlussdiät nur die vereinbarte Diät füttern. Ob und wie das Tier dabei abnehmen soll, mit der Tierarztpraxis besprechen.'),
  (1, 4, 'Abnehmen darf bei einer Nierenerkrankung nicht zu Futterverweigerung oder Muskelabbau führen. Gewicht nur unter tierärztlicher Kontrolle reduzieren.'),
  (1, 6, 'Abnehmen kann den Insulinbedarf verändern. Futtermenge und Insulin nur zusammen mit der Tierarztpraxis anpassen.'),
  (2, 3, 'Ausschlussdiät und Magen-Darm-Diät nicht selbst kombinieren. Die Tierarztpraxis wählt ein Futter, das zu beidem passt.'),
  (2, 4, 'Ausschlussdiät und Nierendiät nicht selbst kombinieren. Die Tierarztpraxis wählt ein Futter, das zu beidem passt.'),
  (2, 5, 'Ausschlussdiät und Harnwegsdiät nicht selbst kombinieren. Die Tierarztpraxis wählt ein Futter, das zu beidem passt.'),
  (2, 6, 'Ausschlussdiät und Diabetes-Fütterung nicht selbst kombinieren. Die Tierarztpraxis wählt ein Futter, das zu beidem passt.'),
  (2, 7, 'Auch Gelenk-Ergänzungsmittel können Auslöser enthalten. Während der Ausschlussdiät nur nach Rücksprache geben.'),
  (4, 5, 'Nieren- und Harnwegsdiäten unterscheiden sich zum Beispiel bei Phosphor, Eiweiss und Mineralstoffen. Welche Diät passt, entscheidet die Tierarztpraxis.'),
  (4, 6, 'Bei Diabetes wird oft eiweissreich gefüttert, bei einer Nierenerkrankung eher eiweiss- und phosphorreduziert. Die Tierarztpraxis legt fest, was Vorrang hat.'),
  (4, 7, 'Omega-3-Fettsäuren und Gelenk-Ergänzungsmittel bei einer Nierenerkrankung nur nach Rücksprache geben.');

-- PLAN-SCHRITTE (animal NULL = Hund und Katze)
INSERT INTO plan_steps (step_id, condition_id, animal, label, text, sort_order) VALUES
  -- 1 Übergewicht
  (1,  1, NULL,    'Futter',      'Vollwertiges Diätfutter zur Gewichtsreduktion.', 1),
  (2,  1, NULL,    'Tagesablauf', 'Tagesration abwiegen und auf mehrere kleine Mahlzeiten verteilen.', 2),
  (3,  1, NULL,    'Leckerlis',   'In die Tagesration einrechnen; beispielsweise einen Teil des abgewogenen Futters als Belohnung verwenden.', 3),
  (4,  1, NULL,    'Kontrolle',   'Gewicht etwa alle zwei Wochen überprüfen und die Menge nach Rücksprache anpassen.', 4),
  (5,  1, 'Katze', 'Wichtig',     'Katzen niemals hungern lassen.', 5),
  (6,  1, NULL,    'Wichtig',     'Normales Futter einfach stark zu reduzieren, kann zu Nährstoffmangel führen.', 6),
  -- 2 Futtermittelallergie oder Unverträglichkeit
  (7,  2, NULL,    'Futter',      'Tierärztlich ausgewählte Ausschlussdiät, beispielsweise mit hydrolysiertem Protein oder einer bisher nicht gefütterten Proteinquelle.', 1),
  (8,  2, NULL,    'Tagesablauf', 'Ausschliesslich die vereinbarte Diät und Wasser anbieten.', 2),
  (9,  2, NULL,    'Leckerlis',   'Keine anderen Snacks, Kauartikel oder Essensreste. Auch aromatisierte Medikamente mit der Tierarztpraxis abklären.', 3),
  (10, 2, NULL,    'Kontrolle',   'Juckreiz, Hautveränderungen und Verdauung dokumentieren. Dauer und Auswertung der Diät gemeinsam festlegen.', 4),
  (11, 2, NULL,    'Wichtig',     '«Getreidefrei» bedeutet nicht automatisch «für Allergiker geeignet».', 5),
  -- 3 Magen-Darm-Erkrankungen
  (12, 3, NULL,    'Futter',      'Leicht verdauliches, vollwertiges Magen-Darm-Diätfutter nach Diagnose.', 1),
  (13, 3, NULL,    'Tagesablauf', 'Wenn das Tier fressen kann, mehrere kleine Portionen anbieten.', 2),
  (14, 3, NULL,    'Vermeiden',   'Essensreste, häufige Futterwechsel und ungeeignete Snacks.', 3),
  (15, 3, NULL,    'Kontrolle',   'Appetit, Erbrechen und Kotbeschaffenheit beobachten.', 4),
  (16, 3, NULL,    'Wichtig',     'Fett- und Ballaststoffgehalt müssen zur Erkrankung passen. Es gibt keinen einheitlichen Plan für alle Verdauungsprobleme.', 5),
  -- 4 Chronische Nierenerkrankung
  (17, 4, NULL,    'Futter',      'Tierärztlich verordnete Nierendiät mit reduziertem Phosphorgehalt.', 1),
  (18, 4, NULL,    'Tagesablauf', 'Auf mehrere gut akzeptierte Portionen verteilen; frisches Wasser jederzeit bereitstellen.', 2),
  (19, 4, NULL,    'Vermeiden',   'Zusätzliche Mineralstoffe oder Nahrungsergänzungen ohne Rücksprache.', 3),
  (20, 4, NULL,    'Kontrolle',   'Futteraufnahme, Gewicht und Blutwerte regelmässig prüfen lassen.', 4),
  (21, 4, NULL,    'Wichtig',     'Die passende Zusammensetzung hängt vom Krankheitsstadium ab. Bei Futterverweigerung die Tierarztpraxis kontaktieren.', 5),
  -- 5 Harnsteine oder Harnwegserkrankungen
  (22, 5, NULL,    'Futter',      'Eine zur diagnostizierten Steinart beziehungsweise Erkrankung passende Diät.', 1),
  (23, 5, NULL,    'Tagesablauf', 'Verordnete Tagesration verteilen und die Wasseraufnahme fördern, beispielsweise mit geeignetem Nassfutter.', 2),
  (24, 5, NULL,    'Vermeiden',   'Eigenständiges Ansäuern des Urins und nicht abgestimmte Zusatzprodukte.', 3),
  (25, 5, NULL,    'Kontrolle',   'Urinuntersuchungen nach tierärztlicher Vorgabe.', 4),
  (26, 5, NULL,    'Wichtig',     'Ein einziges «Urinary»-Futter passt nicht zu allen Harnsteinen.', 5),
  -- 6 Diabetes
  (27, 6, 'Hund',  'Futter',      'Gleichbleibende Futterart und Portionsgrössen; eine angepasste Ballaststoffmenge kann hilfreich sein.', 1),
  (28, 6, 'Katze', 'Futter',      'Häufig eignet sich ein kohlenhydratarmes, proteinreiches Nassfutter, sofern andere Erkrankungen nicht dagegen sprechen.', 1),
  (29, 6, NULL,    'Tagesablauf', 'Fütterungszeiten und Mengen genau mit der Insulinbehandlung abstimmen.', 2),
  (30, 6, NULL,    'Kontrolle',   'Futteraufnahme, Gewicht und Blutzucker nach dem Behandlungsplan überwachen.', 3),
  (31, 6, NULL,    'Wichtig',     'Futter oder Insulindosis nicht eigenständig ändern. Frisst das Tier nicht, vor der nächsten Insulingabe die Tierarztpraxis kontaktieren.', 4),
  -- 7 Gelenkprobleme / Arthrose
  (32, 7, NULL,    'Futter',      'Vollwertiges Futter für ein gesundes Körpergewicht; gegebenenfalls eine tierärztlich empfohlene Gelenkdiät mit Omega-3-Fettsäuren.', 1),
  (33, 7, NULL,    'Tagesablauf', 'Abgewogene Portionen; zusätzliche Snacks berücksichtigen.', 2),
  (34, 7, NULL,    'Kontrolle',   'Gewicht, Beweglichkeit und Muskelzustand beobachten.', 3),
  (35, 7, NULL,    'Wichtig',     'Ergänzungsmittel und ihre Dosierung abklären. Futter ersetzt keine Schmerzbehandlung.', 4);

-- PASSENDE PRODUKTE: Hund und Katze werden beim Anzeigen nach dem gewählten Tier gefiltert.
-- Bisherige Produkte nur dort, wo sie wirklich passen (z. B. nicht «Getreidefrei» bei Allergie).
INSERT INTO product_conditions (product_id, condition_id) VALUES
  (9, 1), (10, 1),
  (11, 2), (12, 2),
  (13, 3), (14, 3),
  (15, 4), (16, 4),
  (17, 5), (18, 5),
  (19, 6), (20, 6),
  (21, 7), (22, 7), (3, 7), (8, 7);

-- SUPPORT: Anfragen, Nachrichten, häufige Fragen
-- (gleich wie update_support.sql, dort für eine bestehende Datenbank)

-- SUPPORT-ANFRAGEN: users 1 : N support_tickets, orders 1 : N support_tickets
-- user_id ist NULL bei Anfragen von Gästen. order_id = optional die betroffene Bestellung.
-- Ausnahme ON DELETE SET NULL: Wird ein Konto oder eine Bestellung gelöscht, bleibt die Anfrage erhalten.
-- ip_address dient nur als Schutz gegen Spam (höchstens 5 Anfragen pro Stunde).
CREATE TABLE support_tickets (
  ticket_id  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    INT UNSIGNED NULL,
  order_id   INT UNSIGNED NULL,
  name       VARCHAR(100) NOT NULL,
  email      VARCHAR(255) NOT NULL,
  category   VARCHAR(30)  NOT NULL,
  subject    VARCHAR(120) NOT NULL,
  status     VARCHAR(20)  NOT NULL DEFAULT 'offen',
  customer_unread TINYINT(1) NOT NULL DEFAULT 0,
  ip_address VARCHAR(45)  NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (ticket_id),
  KEY idx_support_tickets_user (user_id),
  KEY idx_support_tickets_order (order_id),
  KEY idx_support_tickets_status (status),
  CONSTRAINT chk_support_tickets_category CHECK (category IN ('Bestellung', 'Produkt', 'Ernährungsplan', 'Konto', 'Sonstiges')),
  CONSTRAINT chk_support_tickets_status   CHECK (status IN ('offen', 'in Bearbeitung', 'erledigt')),
  CONSTRAINT chk_support_tickets_email    CHECK (email LIKE '%_@_%._%'),
  CONSTRAINT fk_support_tickets_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON DELETE SET NULL,
  CONSTRAINT fk_support_tickets_order FOREIGN KEY (order_id)
    REFERENCES orders (order_id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- NACHRICHTEN EINER ANFRAGE: support_tickets 1 : N support_messages
-- sender: 'kunde' oder 'support'. author_id = wer geschrieben hat (NULL bei Gästen).
CREATE TABLE support_messages (
  message_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  ticket_id  INT UNSIGNED NOT NULL,
  sender     VARCHAR(10)  NOT NULL,
  author_id  INT UNSIGNED NULL,
  message    TEXT         NOT NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (message_id),
  KEY idx_support_messages_ticket (ticket_id),
  KEY idx_support_messages_author (author_id),
  CONSTRAINT chk_support_messages_sender CHECK (sender IN ('kunde', 'support')),
  CONSTRAINT fk_support_messages_ticket FOREIGN KEY (ticket_id)
    REFERENCES support_tickets (ticket_id) ON DELETE CASCADE,
  CONSTRAINT fk_support_messages_author FOREIGN KEY (author_id)
    REFERENCES users (user_id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- HÄUFIGE FRAGEN (FAQ) im Support-Bereich. visible = 0 blendet eine Frage aus.
CREATE TABLE faq (
  faq_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  question   VARCHAR(200) NOT NULL,
  answer     TEXT         NOT NULL,
  sort_order INT          NOT NULL DEFAULT 0,
  visible    TINYINT(1)   NOT NULL DEFAULT 1,
  PRIMARY KEY (faq_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- BEISPIEL-FAQ
INSERT INTO faq (faq_id, question, answer, sort_order) VALUES
  (1, 'Kann ich ohne Konto bestellen?', 'Ja. Du kannst als Gast bestellen und gibst dann einfach deine Kontaktdaten und die Lieferadresse an. Mit einem Konto bleibt dein Warenkorb gespeichert, und du siehst deine Bestellungen, Ernährungspläne und Support-Anfragen jederzeit wieder.', 1),
  (2, 'Welche Zahlungsarten gibt es?', 'Rechnung, TWINT und Kreditkarte. Kartendaten gibst du bei uns nie ein, und wir speichern sie auch nicht: Gespeichert wird nur, welche Zahlungsart du gewählt hast.', 2),
  (3, 'Wo sehe ich meine Bestellungen?', 'Logge dich ein und klicke oben auf «Bestellungen». Dort stehen alle Bestellungen mit Datum, Produkten und Gesamtbetrag.', 3),
  (4, 'Kann ich eine Bestellung ändern oder stornieren?', 'Schreib uns eine Support-Anfrage mit der Kategorie «Bestellung». Wenn du eingeloggt bist, kannst du die betroffene Bestellung direkt auswählen. Wir melden uns so schnell wie möglich.', 4),
  (5, 'Wie funktioniert der Ernährungsplan?', 'Wähle oben im Bereich «Ernährungsplan» dein Tier und eine oder mehrere Krankheiten. Du bekommst Tipps zu Futter und Tagesablauf und passende Produkte. Der Plan ist eine allgemeine Orientierung und ersetzt keine tierärztliche Beratung.', 5),
  (6, 'Mein Tier verträgt das neue Futter nicht. Was nun?', 'Neues Futter am besten über 7 bis 10 Tage langsam unter das alte mischen. Bei Erbrechen, Durchfall oder wenn dein Tier nicht mehr frisst, bitte die Tierarztpraxis kontaktieren. Zum Produkt selbst kannst du uns eine Support-Anfrage mit der Kategorie «Produkt» schicken.', 6),
  (7, 'Wie ändere ich meine Kontodaten oder lösche mein Konto?', 'Schreib uns eine Support-Anfrage mit der Kategorie «Konto». Bitte nie dein Passwort in die Nachricht schreiben.', 7),
  (8, 'Ist das ein echter Shop?', 'Nein, der Tierfutter-Shop ist ein Schulprojekt. Produkte und Preise sind Beispiele. Bestellungen und Anfragen werden gespeichert, aber es wird nichts geliefert oder bezahlt.', 8);
