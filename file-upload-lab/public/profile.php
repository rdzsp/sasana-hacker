<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();
$pageTitle = t('profile.heading');

require __DIR__ . '/includes/header.php';
?>
    <section class="page page-narrow">
      <h1><?= t('profile.heading') ?></h1>

      <div class="profile-card">
        <?php if (!empty($user['avatar'])): ?>
          <img class="profile-avatar" src="uploads/<?= htmlspecialchars($user['avatar']) ?>" alt="">
        <?php else: ?>
          <div class="profile-avatar profile-avatar-placeholder"><?= htmlspecialchars(mb_substr($user['display_name'], 0, 1)) ?></div>
        <?php endif; ?>

        <h2 class="profile-name"><?= htmlspecialchars($user['display_name']) ?></h2>
        <p class="profile-bio"><?= htmlspecialchars($user['bio']) ?></p>
      </div>

      <div class="upload-card">
        <h3><?= t('profile.uploadLabel') ?></h3>
        <!--
          Intentionally vulnerable: this form accepts any file at all, and
          accept="image/*" below is deliberately left off — it's a
          client-side hint a browser file picker can ignore anyway (and
          curl/Burp bypass it trivially), so it wouldn't have been real
          validation even if it were here. See upload.php for the actual
          (missing) server-side check.
        -->
        <form method="post" action="upload.php" enctype="multipart/form-data" class="upload-form">
          <input type="file" name="avatar" required>
          <button type="submit" class="cta"><?= t('profile.uploadSubmit') ?></button>
        </form>
      </div>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
