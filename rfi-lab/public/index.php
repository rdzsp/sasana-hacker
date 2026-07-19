<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$pageTitle = t('home.heading');
$members = [
    ['name' => 'Bima Saputra', 'tag' => 'Hiking & fotografi'],
    ['name' => 'Citra Lestari', 'tag' => 'Baca buku & ngopi'],
    ['name' => 'Dimas Nugraha', 'tag' => 'Musik indie & sepeda'],
];

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <h1><?= htmlspecialchars(t('home.heading')) ?></h1>
  <p class="page-lead"><?= htmlspecialchars(t('home.lead')) ?></p>

  <form class="search-form" method="get" action="index.php">
    <input type="text" name="q" placeholder="<?= htmlspecialchars(t('home.searchPlaceholder')) ?>">
    <button type="submit" class="cta cta-small"><?= htmlspecialchars(t('home.searchButton')) ?></button>
  </form>

  <div class="member-grid">
    <?php foreach ($members as $member): ?>
      <div class="member-card">
        <span class="member-avatar">👤</span>
        <span class="member-name"><?= htmlspecialchars($member['name']) ?></span>
        <span class="member-tag"><?= htmlspecialchars($member['tag']) ?></span>
      </div>
    <?php endforeach; ?>
  </div>

  <a class="my-profile-cta" href="<?= is_safe() ? 'profile-safe.php' : 'profile.php' ?>"><?= htmlspecialchars(t('home.myProfileCta')) ?></a>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
