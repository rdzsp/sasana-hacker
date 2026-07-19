<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
    exit;
}

// Wipes anything uploaded during the lab (including any webshell dropped
// alongside legitimate photos) and resets the demo account's avatar back
// to empty, without touching the account itself.
foreach (glob(__DIR__ . '/uploads/*') as $path) {
    if (is_file($path) && basename($path) !== '.gitkeep') {
        unlink($path);
    }
}
get_db()->exec("UPDATE users SET avatar = ''");

echo json_encode(['status' => 'reset']);
