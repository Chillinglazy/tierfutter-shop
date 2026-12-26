-- Tierfutter-Shop – Update: Passwort vergessen
-- Für eine bestehende Datenbank: legt nur die Tabelle password_resets an (Einmal-Links per E-Mail).
-- Alle Daten bleiben erhalten. Zweimal importieren schadet nicht.
-- Läuft mit MySQL 8 (Workbench) und MariaDB (alwaysdata).
-- MySQL Workbench: Datei öffnen → Blitz-Symbol.
-- alwaysdata (phpMyAdmin): die Online-Variante ohne die Zeile USE nehmen (im Upload-Paket),
-- links die Datenbank anklicken → Importieren.
-- Danach procedures.sql (online: 2_procedures-online.sql) neu importieren: 45 Prozeduren.

SET NAMES utf8mb4;
USE tierfutter_shop;

-- PASSWORT VERGESSEN: users 1 : N password_resets
-- Einmal-Links zum Zurücksetzen. Gespeichert wird nur der SHA-256-Fingerabdruck des Schlüssels
-- (wer die Datenbank sieht, kann damit kein Passwort ändern). Gilt 60 Minuten, nach Gebrauch gelöscht.
CREATE TABLE IF NOT EXISTS password_resets (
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
