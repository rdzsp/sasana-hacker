<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
    exit;
}

// Wipes anything uploaded during the lab and clears the photos table,
// same as the other File Upload labs' reset.php...
foreach (glob(__DIR__ . '/uploads/*') as $path) {
    if (is_file($path) && basename($path) !== '.gitkeep') {
        unlink($path);
    }
}
get_db()->exec('DELETE FROM photos');

// ...and additionally truncates www-data's authorized_keys back to empty
// (without deleting the file itself, so its ownership/permissions from
// the Dockerfile are untouched) -- otherwise a key planted there via the
// path-traversal upload would survive every reset, which would defeat
// the point of the "reset lab" button.
$authorizedKeys = '/var/www/.ssh/authorized_keys';
if (is_file($authorizedKeys)) {
    file_put_contents($authorizedKeys, '');
}

echo json_encode(['status' => 'reset']);
