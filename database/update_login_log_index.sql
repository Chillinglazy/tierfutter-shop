-- Tierfutter-Shop – Update: Index für die Löschfrist des Login-Protokolls
-- Für eine bestehende Datenbank: ergänzt in der Tabelle login_log den Index idx_login_log_at (Spalte login_at).
-- Grund: Bei jedem Login und einmal pro Besuch löscht der Shop Einträge, die älter als 6 Monate sind.
-- Ohne Index liest die Datenbank dafür jedes Mal die ganze Tabelle (300 000 Einträge ≈ 0,3 Sekunden)
-- und hält andere Logins so lange auf. Mit Index geht es in Millisekunden. Daten bleiben erhalten.
-- Läuft mit MySQL 8 (MySQL Workbench) und mit MariaDB (alwaysdata, phpMyAdmin).
-- MySQL Workbench: Datei öffnen → Blitz-Symbol (ganzes Skript ausführen).
-- alwaysdata (phpMyAdmin): die Online-Variante ohne die Zeile USE nehmen (im Upload-Paket),
-- links die Datenbank anklicken → Importieren.
-- Zweimal ausführen schadet nicht (der Index wird nur angelegt, wenn er fehlt).
-- (Bei einer neuen Installation reicht schema.sql, dort ist der Index schon enthalten.)

SET NAMES utf8mb4;
USE tierfutter_shop;

-- MySQL kennt "CREATE INDEX IF NOT EXISTS" nicht. Darum zuerst in information_schema
-- nachsehen, ob der Index schon da ist, und den ALTER-Befehl nur dann ausführen.
SET @fehlt = (SELECT COUNT(*) = 0 FROM information_schema.STATISTICS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'login_log' AND INDEX_NAME = 'idx_login_log_at');
SET @sql = IF(@fehlt,
  'ALTER TABLE login_log ADD KEY idx_login_log_at (login_at)',
  'SELECT ''Index login_log.idx_login_log_at ist schon vorhanden.'' AS hinweis');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
