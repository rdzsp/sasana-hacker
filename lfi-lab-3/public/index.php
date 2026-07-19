<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$message = null;
$messageType = 'success';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['catatan']) && $_FILES['catatan']['error'] === UPLOAD_ERR_OK) {
    // "Validation": the original filename must end in .txt AND the file's
    // detected MIME type must be text/plain. Both checks are exactly what
    // a "notes app" should reasonably ask for — and the client picks the
    // filename (and therefore its extension) itself, so the first check
    // is free to satisfy. The second one, finfo's magic-byte sniffing,
    // does draw one real distinction: a file that STARTS with a PHP open
    // tag gets classified as text/x-php, not text/plain, and is rejected
    // here. It only looks at the leading bytes, though — a note that
    // opens with a line or two of ordinary prose and only THEN drops into
    // a PHP tag still reads as "mostly text" to finfo and sails through
    // as text/plain, tag and all. Unlike Fotoin/Jepretin's old image
    // check, no binary polyglot trick is needed — just an ordinary
    // sentence in front of the payload — because nothing here (or
    // anywhere else in this app) ever inspects what the text SAYS, only
    // how it starts.
    $originalName = $_FILES['catatan']['name'];
    $extension = strtolower((string) pathinfo($originalName, PATHINFO_EXTENSION));
    $finfo = finfo_open(FILEINFO_MIME_TYPE);
    $mimeType = finfo_file($finfo, $_FILES['catatan']['tmp_name']);
    finfo_close($finfo);

    if ($extension === 'txt' && $mimeType === 'text/plain') {
        // Filename is a random UUIDv4, never the client-supplied name —
        // this blocks path traversal via the filename itself AND stops
        // anyone from just guessing another visitor's uploaded filename.
        // It does NOT stop the person who uploaded their OWN payload from
        // finding it again, though: the filename is handed straight back
        // to them in the success message below.
        $bytes = random_bytes(16);
        $bytes[6] = chr((ord($bytes[6]) & 0x0f) | 0x40);
        $bytes[8] = chr((ord($bytes[8]) & 0x3f) | 0x80);
        $hex = bin2hex($bytes);
        $uuid = sprintf(
            '%s-%s-%s-%s-%s',
            substr($hex, 0, 8),
            substr($hex, 8, 4),
            substr($hex, 12, 4),
            substr($hex, 16, 4),
            substr($hex, 20, 12)
        );
        $filename = $uuid . '.txt';
        move_uploaded_file($_FILES['catatan']['tmp_name'], __DIR__ . '/uploads/' . $filename);
        $message = t('upload.success', ['path' => 'uploads/' . $filename]);
    } else {
        $message = t('upload.error');
        $messageType = 'error';
    }
}

$pageTitle = t('home.heading');
$notes = array_values(array_diff(scandir(__DIR__ . '/uploads') ?: [], ['.', '..', '.gitkeep']));

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <h1><?= htmlspecialchars(t('home.heading')) ?></h1>
  <p class="page-lead"><?= htmlspecialchars(t('home.lead')) ?></p>

  <?php if ($message !== null): ?>
    <p class="upload-message upload-message-<?= $messageType ?>"><?= htmlspecialchars($message) ?></p>
  <?php endif; ?>

  <div class="upload-card">
    <h3><?= htmlspecialchars(t('upload.heading')) ?></h3>
    <form class="upload-form" method="post" enctype="multipart/form-data">
      <label>
        <?= htmlspecialchars(t('upload.label')) ?>
        <input type="file" name="catatan" accept=".txt" required>
      </label>
      <button type="submit" class="cta cta-small"><?= htmlspecialchars(t('upload.submit')) ?></button>
    </form>
  </div>

  <ul class="note-list">
    <?php foreach ($notes as $note): ?>
      <li class="note-item">
        <span class="note-icon">📄</span>
        <a href="uploads/<?= htmlspecialchars($note) ?>"><?= htmlspecialchars($note) ?></a>
      </li>
    <?php endforeach; ?>
  </ul>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
