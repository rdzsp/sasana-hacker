<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$catatan = $_GET['catatan'] ?? 'drafts/contoh-draf.txt';
$pageTitle = 'Pratinjau Catatan';

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <p class="preview-banner">Untuk tim moderasi saja — dipakai mengecek isi catatan sebelum dipublikasikan.</p>
<?php
// Same bare include($_GET[...]) pattern as the other LFI labs (Bacain and
// Majalahin's preview.php): no suffix appended, no base directory joined
// in. Built to preview a note's content before it's shared publicly, so
// nobody thought to restrict it to drafts/ or a .txt extension.
//
// Combined with index.php's upload feature, this is the classic "LFI +
// arbitrary file upload = RCE" chain — and a much lighter-weight one than
// Fotoin/Jepretin's old image-upload version: index.php only accepts
// .txt files with a text/plain MIME type, and finfo's sniffing only ever
// checks how the file STARTS, never what it says further in. So instead
// of a binary image polyglot, the trick here is just an ordinary line of
// note text in front of the PHP tag — e.g. "Draf catatan buat besok."
// followed by a line invoking a shell-execution function — still reads
// as text/plain to finfo, still executes fully once include()'d. Note
// the random UUID filename the upload success message hands back, then:
//   ?catatan=uploads/<that-uuid>.txt
// runs the embedded PHP straight through include(), because include()
// executes whatever PHP tags a file contains regardless of its
// extension — ".txt" only ever meant anything to the upload check, never
// to PHP itself.
//
// display_errors is left at PHP's own compiled-in default (On — neither
// this lab nor its base php:8.3-apache image ships a php.ini overriding
// it), so pointing this at a path that doesn't exist doesn't fail
// silently — it echoes the full absolute path PHP tried, e.g.
//   Warning: include(/var/www/html/does-not-exist.txt): Failed to open
//   stream ... in /var/www/html/preview.php on line N
// which is exactly how someone who hasn't seen an upload's success
// message (or is chaining this from an entirely different bug) can
// still map out where the document root — and therefore uploads/ —
// actually sits on disk, with no prior knowledge of this app's layout.
include($catatan);
?>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
