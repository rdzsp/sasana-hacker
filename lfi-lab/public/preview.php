<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

// Guard: keeps the two URL trees genuinely separated — see the matching
// comment in sqli-lab/app.py.
if (is_safe()) {
    http_response_code(404);
    exit;
}

$file = $_GET['file'] ?? 'drafts/contoh-draf.txt';
$pageTitle = 'Pratinjau Draf';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <p class="preview-banner">Untuk penggunaan tim redaksi saja — draf belum diterbitkan.</p>
<?php
// Intentionally vulnerable, and more severe than article.php's sink: this
// internal draft-preview tool takes the path straight from the query
// string with NO suffix appended and NO base directory joined at all —
// `file` goes directly into include(). It was built to preview plain-text
// drafts before they're formatted, so nobody ever thought to restrict it
// to a `drafts/` folder or a .txt extension; whatever this resolves to is
// included as-is.
//
// That makes two classic techniques directly reachable here, with no
// suffix to work around:
//   - Straight traversal to arbitrary files, e.g.
//     ?file=../../../../etc/passwd
//   - nginx access-log poisoning: send any request to this app with a
//     User-Agent header crafted to contain a short PHP code snippet
//     (one that shells out to run an OS command via a query-string
//     argument), then ?file=../../../../var/log/nginx/access.log plus
//     that same argument — the poisoned line in the log gets executed,
//     not just displayed, because include() runs PHP tags in whatever
//     file it opens regardless of that file's own extension.
include($file);
?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
