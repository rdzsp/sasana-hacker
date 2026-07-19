<?php
/**
 * @var array|null $user
 * @var string     $pageTitle
 */
?><!doctype html>
<html lang="<?= htmlspecialchars(get_lang()) ?>">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title><?= htmlspecialchars($pageTitle ?? 'Fotoin') ?> &middot; Fotoin</title>
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <div class="sasanahacker-bar">
    <span><?= t('bar.label') ?></span>
    <a href="/vulnerabilities/file-server-side/file-upload"><?= t('bar.back') ?></a>
  </div>

  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="<?= $user !== null ? 'feed.php' : 'login.php' ?>">
        <span class="brand-mark">📷</span>
        <span class="brand-name">Fotoin</span>
      </a>
      <?php if ($user !== null): ?>
        <nav class="main-nav">
          <a href="feed.php"><?= t('nav.feed') ?></a>
          <a href="profile.php"><?= t('nav.profile') ?></a>
        </nav>
        <div class="header-account">
          <span class="account-name"><?= htmlspecialchars($user['display_name']) ?></span>
          <form method="post" action="logout.php">
            <button type="submit" class="link-button"><?= t('nav.logout') ?></button>
          </form>
        </div>
      <?php else: ?>
        <div class="header-account">
          <a class="cta cta-small" href="login.php"><?= t('nav.login') ?></a>
        </div>
      <?php endif; ?>
    </div>
  </header>

  <main>
