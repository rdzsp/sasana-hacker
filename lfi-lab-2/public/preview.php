<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$file = $_GET['file'] ?? 'drafts/contoh-draf.txt';
$pageTitle = 'Pratinjau Draf';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <p class="preview-banner">Untuk penggunaan tim redaksi saja — draf belum diterbitkan.</p>
<?php
// Same bug as Bacain's preview.php (lfi-lab), different log target: this
// internal draft-preview tool passes `file` straight into include() with
// NO suffix appended and NO base directory joined — whatever it resolves
// to is included as-is.
//
//   - Straight traversal to arbitrary files, e.g.
//     ?file=../../../../etc/passwd
//   - Apache access-log poisoning: Debian's apache2 package logs the
//     "combined" format to /var/log/apache2/access.log by default, which
//     records the User-Agent header verbatim on every request — no
//     config change needed (unlike nginx's lab, where the format had to
//     be declared explicitly). Send any request here with a User-Agent
//     crafted to contain a short PHP snippet (one that shells out to run
//     an OS command via a query-string argument), then
//     ?file=../../../../var/log/apache2/access.log plus that same
//     argument — the poisoned line executes, not just displays, because
//     include() runs PHP tags in whatever file it opens regardless of
//     that file's own extension.
include($file);
?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
