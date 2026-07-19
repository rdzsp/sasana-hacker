<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$page = $_GET['page'] ?? 'pages/desain';
$pageTitle = 'Artikel';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
<?php
// Same bug as Bacain's article.php (lfi-lab): `page` is concatenated
// straight into an include() path with ".php" appended, no allowlist, no
// base directory joined in either — so it resolves relative to this
// script's own directory, same as any ordinary PHP include().
//
// The appended ".php" blocks straight traversal to non-PHP files
// (?page=../../../../etc/passwd -> .../etc/passwd.php doesn't exist),
// but not the php://filter wrapper: the suffix just becomes part of its
// `resource=` argument, e.g.
//   ?page=php://filter/convert.base64-encode/resource=../preview
// reads (not executes) preview.php's own source, base64-encoded.
include($page . '.php');
?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
