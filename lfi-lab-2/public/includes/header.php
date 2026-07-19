<?php
/**
 * @var string $pageTitle
 */
?><!doctype html>
<html lang="<?= htmlspecialchars(get_lang()) ?>">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title><?= htmlspecialchars($pageTitle ?? 'Majalahin') ?> &middot; Majalahin</title>
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <div class="sasanahacker-bar">
    <span><?= t('bar.label') ?></span>
    <a href="/vulnerabilities/file-server-side/lfi"><?= t('bar.back') ?></a>
  </div>

  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="index.php">
        <span class="brand-mark">📖</span>
        <span class="brand-name">Majalahin</span>
      </a>
      <nav class="main-nav">
        <a href="index.php"><?= t('nav.home') ?></a>
      </nav>
    </div>
  </header>

  <main>
