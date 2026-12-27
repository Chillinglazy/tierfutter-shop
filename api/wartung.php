<?php
// WARTUNG: Während der Wartung leitet .htaccess alle Shop-API-Aufrufe hierher.
// Antwortet mit 503 und einer freundlichen Meldung, die script.js anzeigt. Braucht keine Datenbank.
// wartung: Daran erkennt script.js die Wartung (Anmeldefenster zeigt dann den Weg zum Admin-Login).
header('Content-Type: application/json; charset=utf-8');
header('Retry-After: 900');
http_response_code(503);
echo json_encode(['error' => 'Wir aktualisieren gerade den Shop und sind in wenigen Minuten wieder da. Dein Warenkorb bleibt gespeichert.', 'wartung' => true], JSON_UNESCAPED_UNICODE);
