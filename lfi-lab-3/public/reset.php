<?php

declare(strict_types=1);

header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
    exit;
}

// Wipes anything uploaded during the lab, including any malicious .txt
// payload planted alongside legitimate notes — same end state as a
// freshly started container.
foreach (glob(__DIR__ . '/uploads/*') as $path) {
    if (is_file($path) && basename($path) !== '.gitkeep') {
        unlink($path);
    }
}

echo json_encode(['status' => 'reset']);
