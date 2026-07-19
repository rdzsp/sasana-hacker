<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();
$pageTitle = t('application.heading');

$uploadSuccess = !empty($_SESSION['upload_success']);
unset($_SESSION['upload_success']);

require __DIR__ . '/includes/header.php';
?>
    <section class="page page-narrow">
      <h1><?= t('application.heading') ?></h1>
      <p class="page-lead"><?= t('application.lead') ?></p>

      <div class="cv-card">
        <?php // No filename, path, or link is ever rendered here on purpose
        // (see upload.php) -- this comment is server-side (PHP, stripped
        // before the response is sent), unlike an HTML comment, which
        // would leak straight into view-source. ?>
        <?php if ($user['cv_filename'] !== ''): ?>
          <p class="cv-status cv-status-uploaded">✅ <?= t('application.cvOnFile') ?></p>
        <?php else: ?>
          <p class="cv-status">📄 <?= t('application.cvMissing') ?></p>
        <?php endif; ?>

        <form method="post" action="upload.php" enctype="multipart/form-data" class="upload-form">
          <input type="file" name="cv" required>
          <button type="submit" class="cta"><?= t('application.uploadSubmit') ?></button>
        </form>

        <?php if ($uploadSuccess): ?>
          <p class="form-success"><?= t('application.uploadSuccess') ?></p>
        <?php endif; ?>
      </div>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
