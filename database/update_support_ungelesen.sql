-- Tierfutter-Shop – Update: Zahl bei "Meine Support-Anfragen" (neue Antwort vom Support)
-- Für eine bestehende Datenbank mit Support-Tabellen (update_support.sql schon importiert):
-- ergänzt nur die Spalte support_tickets.customer_unread. Alle Daten bleiben erhalten.
-- Zweimal importieren schadet nicht. Läuft mit MySQL 8 (Workbench) und MariaDB (alwaysdata).
-- MySQL Workbench: Datei öffnen → Blitz-Symbol.
-- alwaysdata (phpMyAdmin): die Online-Variante ohne die Zeile USE nehmen (5_update_support_ungelesen.sql
-- im Upload-Paket), links die Datenbank anklicken → Importieren.
-- Danach procedures.sql (online: 2_procedures-online.sql) neu importieren: 35 Prozeduren.

SET NAMES utf8mb4;
USE tierfutter_shop;

-- customer_unread = 1: Der Support hat geantwortet, der Kunde hat "Meine Anfragen" seither nicht geöffnet.
-- MySQL kennt "ADD COLUMN IF NOT EXISTS" nicht. Darum zuerst in information_schema
-- nachsehen, ob die Spalte schon da ist, und den ALTER-Befehl nur dann ausführen.
SET @fehlt = (SELECT COUNT(*) = 0 FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'support_tickets' AND COLUMN_NAME = 'customer_unread');
SET @sql = IF(@fehlt,
  'ALTER TABLE support_tickets ADD COLUMN customer_unread TINYINT(1) NOT NULL DEFAULT 0 AFTER status',
  'SELECT ''Spalte support_tickets.customer_unread ist schon vorhanden.'' AS hinweis');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
