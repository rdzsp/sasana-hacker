<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();
$pageTitle = t('gallery.heading');

$stmt = get_db()->prepare('SELECT * FROM photos WHERE user_id = ? ORDER BY id DESC');
$stmt->execute([$user['id']]);
$photos = $stmt->fetchAll(PDO::FETCH_ASSOC);

$uploadError = !empty($_SESSION['upload_error']);
unset($_SESSION['upload_error']);

require __DIR__ . '/includes/header.php';
?>
    <section class="page">
      <h1><?= t('gallery.heading') ?></h1>
      <p class="page-lead"><?= t('gallery.lead') ?></p>

      <div class="upload-card">
        <h3><?= t('gallery.uploadLabel') ?></h3>
        <p class="upload-hint"><?= t('gallery.uploadHint') ?></p>
        <!--
          Intentionally vulnerable: unlike Fotoin, this form's handler
          (upload.php) DOES check something before accepting the file --
          but it only checks the Content-Type the browser/client declared
          for this part of the request, which is just a value the sender
          chooses. See upload.php for exactly what that means.
        -->
        <form method="post" action="upload.php" enctype="multipart/form-data" class="upload-form">
          <input type="file" name="photo" required>
          <button type="submit" class="cta"><?= t('gallery.uploadSubmit') ?></button>
        </form>
        <?php if ($uploadError): ?>
          <p class="form-error"><?= t('gallery.uploadError') ?></p>
        <?php endif; ?>
      </div>

      <?php if (count($photos) === 0): ?>
        <p class="gallery-empty"><?= t('gallery.empty') ?></p>
      <?php else: ?>
        <div class="gallery-grid">
          <?php foreach ($photos as $photo): ?>
            <a class="gallery-item" href="uploads/<?= htmlspecialchars($photo['filename']) ?>" target="_blank" rel="noopener">
              <img src="uploads/<?= htmlspecialchars($photo['filename']) ?>" alt="" loading="lazy">
            </a>
          <?php endforeach; ?>
        </div>
      <?php endif; ?>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
