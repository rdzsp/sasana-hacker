<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

// Guard: keeps the two URL trees genuinely separated — see the matching
// comment in sqli-lab/app.py.
if (is_safe()) {
    http_response_code(404);
    exit;
}

$page = $_GET['page'] ?? 'pages/teknologi';
$pageTitle = 'Artikel';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
<?php
// Intentionally vulnerable: `page` is concatenated straight into an
// include() path with the ".php" suffix appended, and nothing else — no
// allowlist, no basename(), no realpath()-then-check-prefix. Because the
// path has no base directory joined in either, it resolves exactly the
// way PHP resolves any relative include: first relative to this script's
// own directory, then via include_path — so "../includes/header" reaches
// this app's own source, and enough "../" segments reach anywhere else
// on disk the php-fpm user can read.
//
// The appended ".php" blocks the textbook traversal payload
// (?page=../../../../etc/passwd -> .../etc/passwd.php, which doesn't
// exist) but does NOT block the php://filter wrapper: appending ".php"
// to a wrapper URL just becomes part of its `resource=` argument, e.g.
//   ?page=php://filter/convert.base64-encode/resource=../preview
// becomes resource=../preview.php, read (not executed) and returned
// base64-encoded — the modern equivalent of the classic null-byte
// truncation trick, which doesn't work here since PHP 8.3 rejects
// embedded NUL bytes in filesystem paths outright.
include($page . '.php');
?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
