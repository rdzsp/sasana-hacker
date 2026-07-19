<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$pageTitle = t('home.heading');
$articles = [
    ['slug' => 'pages/teknologi', 'title' => 'Adopsi IoT di Sektor Pertanian Meningkat'],
    ['slug' => 'pages/kesehatan', 'title' => 'Puskesmas Diminta Perbanyak Konsultasi Gizi Anak'],
    ['slug' => 'pages/olahraga', 'title' => 'Klub Voli Amatir Kota Kian Diminati Anak Muda'],
    ['slug' => 'pages/ekonomi', 'title' => 'UMKM Kuliner Beralih ke Pembayaran QRIS'],
    ['slug' => 'pages/hiburan', 'title' => 'Festival Musik Indie Lokal Kembali Digelar'],
];

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <h1><?= htmlspecialchars(t('home.heading')) ?></h1>
  <p class="page-lead"><?= htmlspecialchars(t('home.lead')) ?></p>

  <div class="article-list">
    <?php foreach ($articles as $article): ?>
      <?php
        // Vulnerable article.php expects the full "pages/<key>" slug;
        // the safe twin's fixed allowlist is keyed by the bare name only
        // (see article-safe.php) — same articles, different link shape.
        $key = basename($article['slug']);
        $href = is_safe()
            ? 'article-safe.php?page=' . urlencode($key)
            : 'article.php?page=' . urlencode($article['slug']);
      ?>
      <a class="article-card" href="<?= htmlspecialchars($href) ?>">
        <span class="article-card-title"><?= htmlspecialchars($article['title']) ?></span>
        <span class="article-card-cta"><?= htmlspecialchars(t('home.readMore')) ?></span>
      </a>
    <?php endforeach; ?>
  </div>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
