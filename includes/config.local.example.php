<?php
// VORLAGE für die Datenbank-Zugangsdaten.
// Diese Datei kopieren, die Kopie in config.local.php umbenennen und die Werte anpassen.
// config.local.php wird nicht in Git gespeichert (.gitignore).
// alwaysdata: Host, Datenbankname, Benutzer und Passwort aus dem Panel
// (Databases -> MySQL) eintragen. Die Datei kommt nach www/includes/.

const DB_HOST = 'mysql-KONTO.alwaysdata.net';
const DB_NAME = 'KONTO_shop';
const DB_USER = 'KONTO';
const DB_PASS = 'PASSWORT_EINTRAGEN';

// STORED PROCEDURES: true = die Website ruft database/procedures.sql mit CALL auf.
// Dafür muss procedures.sql (online: 2_procedures-online.sql) importiert sein.
// false = Notlösung ohne Prozeduren (Prepared Statements direkt in PHP).
const DB_PROCEDURES = true;
