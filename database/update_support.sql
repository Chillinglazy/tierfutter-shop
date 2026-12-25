-- Tierfutter-Shop – Update: Support (Anfragen, Nachrichten, häufige Fragen)
-- Für eine bestehende Datenbank: legt nur die Tabellen support_tickets, support_messages
-- und faq an und trägt die Beispiel-FAQ ein. Benutzer, Bestellungen und alle anderen Daten bleiben erhalten.
-- Zweimal importieren schadet nicht. Läuft mit MySQL 8 (Workbench) und MariaDB (alwaysdata).
-- MySQL Workbench: Datei öffnen → Blitz-Symbol.
-- alwaysdata (phpMyAdmin): die Online-Variante ohne die Zeile USE nehmen (4_update_support.sql
-- im Upload-Paket), links die Datenbank anklicken → Importieren.
-- Danach procedures.sql (online: 2_procedures-online.sql) neu importieren: Sie enthält die Support-Prozeduren.

SET NAMES utf8mb4;
USE tierfutter_shop;

-- SUPPORT-ANFRAGEN: users 1 : N support_tickets, orders 1 : N support_tickets
-- user_id ist NULL bei Anfragen von Gästen. order_id = optional die betroffene Bestellung.
-- Ausnahme ON DELETE SET NULL: Wird ein Konto oder eine Bestellung gelöscht, bleibt die Anfrage erhalten.
-- ip_address dient nur als Schutz gegen Spam (höchstens 5 Anfragen pro Stunde).
CREATE TABLE IF NOT EXISTS support_tickets (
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
CREATE TABLE IF NOT EXISTS support_messages (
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
CREATE TABLE IF NOT EXISTS faq (
  faq_id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  question   VARCHAR(200) NOT NULL,
  answer     TEXT         NOT NULL,
  sort_order INT          NOT NULL DEFAULT 0,
  visible    TINYINT(1)   NOT NULL DEFAULT 1,
  PRIMARY KEY (faq_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- BEISPIEL-FAQ (feste IDs; INSERT IGNORE überschreibt keine geänderten Texte)
INSERT IGNORE INTO faq (faq_id, question, answer, sort_order) VALUES
  (1, 'Kann ich ohne Konto bestellen?', 'Ja. Du kannst als Gast bestellen und gibst dann einfach deine Kontaktdaten und die Lieferadresse an. Mit einem Konto bleibt dein Warenkorb gespeichert, und du siehst deine Bestellungen, Ernährungspläne und Support-Anfragen jederzeit wieder.', 1),
  (2, 'Welche Zahlungsarten gibt es?', 'Rechnung, TWINT und Kreditkarte. Kartendaten gibst du bei uns nie ein, und wir speichern sie auch nicht: Gespeichert wird nur, welche Zahlungsart du gewählt hast.', 2),
  (3, 'Wo sehe ich meine Bestellungen?', 'Logge dich ein und klicke oben auf «Bestellungen». Dort stehen alle Bestellungen mit Datum, Produkten und Gesamtbetrag.', 3),
  (4, 'Kann ich eine Bestellung ändern oder stornieren?', 'Schreib uns eine Support-Anfrage mit der Kategorie «Bestellung». Wenn du eingeloggt bist, kannst du die betroffene Bestellung direkt auswählen. Wir melden uns so schnell wie möglich.', 4),
  (5, 'Wie funktioniert der Ernährungsplan?', 'Wähle oben im Bereich «Ernährungsplan» dein Tier und eine oder mehrere Krankheiten. Du bekommst Tipps zu Futter und Tagesablauf und passende Produkte. Der Plan ist eine allgemeine Orientierung und ersetzt keine tierärztliche Beratung.', 5),
  (6, 'Mein Tier verträgt das neue Futter nicht. Was nun?', 'Neues Futter am besten über 7 bis 10 Tage langsam unter das alte mischen. Bei Erbrechen, Durchfall oder wenn dein Tier nicht mehr frisst, bitte die Tierarztpraxis kontaktieren. Zum Produkt selbst kannst du uns eine Support-Anfrage mit der Kategorie «Produkt» schicken.', 6),
  (7, 'Wie ändere ich meine Kontodaten oder lösche mein Konto?', 'Schreib uns eine Support-Anfrage mit der Kategorie «Konto». Bitte nie dein Passwort in die Nachricht schreiben.', 7),
  (8, 'Ist das ein echter Shop?', 'Nein, der Tierfutter-Shop ist ein Schulprojekt. Produkte und Preise sind Beispiele. Bestellungen und Anfragen werden gespeichert, aber es wird nichts geliefert oder bezahlt.', 8);
