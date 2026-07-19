<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

if (!is_safe()) {
    http_response_code(404);
    exit;
}

// Fixed: user input never reaches include() at all. `page` only ever
// selects a KEY into a fixed allowlist of real, known-good local paths —
// there is no string concatenation, no wrapper scheme, and nothing to
// traverse, because the include() argument on the line below is always
// one of the literal strings on the right-hand side of this array, never
// anything derived from the request.
$pages = [
    'teknologi' => __DIR__ . '/pages/teknologi.php',
    'kesehatan' => __DIR__ . '/pages/kesehatan.php',
    'olahraga' => __DIR__ . '/pages/olahraga.php',
    'ekonomi' => __DIR__ . '/pages/ekonomi.php',
    'hiburan' => __DIR__ . '/pages/hiburan.php',
];

$requested = $_GET['page'] ?? 'teknologi';
$path = $pages[$requested] ?? null;

// Resolved and validated BEFORE any output is sent — setting the status
// code after header.php has already flushed HTML would be a no-op, since
// HTTP headers can't change once the response body has started.
if ($path === null) {
    http_response_code(404);
    exit;
}

$pageTitle = 'Artikel';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
<?php include($path); ?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
