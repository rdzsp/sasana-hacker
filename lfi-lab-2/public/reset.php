<?php

declare(strict_types=1);

header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
    exit;
}

// Truncates the Apache access log back to empty, wiping out any poisoned
// User-Agent lines planted for the log-poisoning case (and any earlier
// broken-PHP-syntax lines that would otherwise break every include()
// after them) — same end state as a freshly started container. Apache's
// own already-open file handle for this log is unaffected by the
// truncation, same as nginx's in Bacain (lfi-lab).
file_put_contents('/var/log/apache2/access.log', '');

echo json_encode(['status' => 'reset']);
