<?php
// HÄUFIGE FRAGEN für den Support-Bereich (ohne Login).
// Antwort: {faq: [{faq_id, question, answer}, ...]}
require __DIR__ . '/../../includes/config.php';

if (USE_PROCEDURES) {
  $rows = db_call($pdo, 'sp_faq_liste()')[0] ?? [];
} else {
  $rows = $pdo->query('SELECT faq_id, question, answer FROM faq WHERE visible = 1 ORDER BY sort_order, faq_id')->fetchAll();
}

json_response(['faq' => array_map(fn($r) => [
  'faq_id' => (int) $r['faq_id'],
  'question' => $r['question'],
  'answer' => $r['answer'],
], $rows)]);
