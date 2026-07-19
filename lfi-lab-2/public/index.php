<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$pageTitle = t('home.heading');
$articles = [
    ['slug' => 'pages/desain', 'title' => 'Tren Desain Kemasan Lokal Makin Berani Berwarna'],
    ['slug' => 'pages/perjalanan', 'title' => 'Wisata Kereta Api Wisata Kembali Diminati Keluarga'],
    ['slug' => 'pages/finansial', 'title' => 'Generasi Muda Mulai Melirik Reksa Dana Pasar Uang'],
    ['slug' => 'pages/kuliner', 'title' => 'Kopi Susu Kekinian Bergeser ke Rasa yang Lebih Ringan'],
    ['slug' => 'pages/otomotif', 'title' => 'Motor Listrik Konversi Diminati Komunitas Klasik'],
];

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <h1><?= htmlspecialchars(t('home.heading')) ?></h1>
  <p class="page-lead"><?= htmlspecialchars(t('home.lead')) ?></p>

  <div class="article-list">
    <?php foreach ($articles as $article): ?>
      <a class="article-card" href="article.php?page=<?= urlencode($article['slug']) ?>">
        <span class="article-card-title"><?= htmlspecialchars($article['title']) ?></span>
        <span class="article-card-cta"><?= htmlspecialchars(t('home.readMore')) ?></span>
      </a>
    <?php endforeach; ?>
  </div>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
