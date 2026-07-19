<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

if (!is_safe()) {
    http_response_code(404);
    exit;
}

// Fixed, two layers deep rather than just one:
//
//   1. The requested draft is never include()'d at all — it's read as
//      plain text with file_get_contents() and escaped with
//      htmlspecialchars() before being echoed. Even if an attacker somehow
//      got a path outside drafts/ past the check below, any PHP tags in
//      that file would be displayed as inert text on the page, never
//      executed — this alone closes off both the traversal-to-RCE and
//      log-poisoning-to-RCE paths the vulnerable preview.php has.
//
//   2. The requested filename is still resolved against a fixed base
//      directory and validated with realpath(): if the resolved real
//      path doesn't start with drafts/'s own real path (as a full
//      directory prefix, with the trailing separator included so
//      "drafts-evil" can't pass a bare-prefix check against "drafts"),
//      or realpath() itself returns false because the file doesn't
//      exist, the request is rejected outright.
//
// Resolved and validated BEFORE any output is sent — setting the status
// code after header.php has already flushed HTML would be a no-op, since
// HTTP headers can't change once the response body has started.
$draftsDir = realpath(__DIR__ . '/drafts');
$requested = $_GET['file'] ?? 'contoh-draf.txt';
$resolved = realpath($draftsDir . '/' . basename($requested));

if ($resolved === false || !str_starts_with($resolved, $draftsDir . DIRECTORY_SEPARATOR)) {
    http_response_code(404);
    exit;
}

$pageTitle = 'Pratinjau Draf';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <p class="preview-banner">Untuk penggunaan tim redaksi saja — draf belum diterbitkan.</p>
  <pre><?= htmlspecialchars(file_get_contents($resolved)) ?></pre>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
