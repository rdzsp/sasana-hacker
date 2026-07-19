<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();
$pageTitle = t('feed.heading');

// Everything on this page other than the header/nav is decorative: static
// seed posts from fictional friends, with no working post/like/comment
// functionality (no form submits anywhere on this page) — the same
// "everything else is inert" pattern the Twider/Klikin/Xosial labs use.
// The one real, functional (and vulnerable) feature in this lab lives on
// profile.php — see upload.php for the sink.
$posts = [
    [
        'name' => 'Rangga Wijaya',
        'initial' => 'R',
        'color' => '#f97316',
        'caption' => 'Sore-sore healing di pantai 🌊',
        'likes' => 128,
        'comments' => 12,
    ],
    [
        'name' => 'Dinda Puspita',
        'initial' => 'D',
        'color' => '#ec4899',
        'caption' => 'Nyobain kedai kopi baru, enak banget ☕',
        'likes' => 84,
        'comments' => 5,
    ],
    [
        'name' => 'Fajar Nugroho',
        'initial' => 'F',
        'color' => '#8b5cf6',
        'caption' => 'Weekend hiking trip, capek tapi worth it 🥾',
        'likes' => 201,
        'comments' => 23,
    ],
];

require __DIR__ . '/includes/header.php';
?>
    <section class="page">
      <h1><?= t('feed.heading') ?></h1>

      <div class="post-list">
        <?php foreach ($posts as $post): ?>
          <article class="post-card">
            <div class="post-header">
              <span class="post-avatar" style="background:<?= htmlspecialchars($post['color']) ?>"><?= htmlspecialchars($post['initial']) ?></span>
              <span class="post-name"><?= htmlspecialchars($post['name']) ?></span>
            </div>
            <div class="post-photo" style="background:linear-gradient(135deg, <?= htmlspecialchars($post['color']) ?>, #1f1230)"></div>
            <p class="post-caption"><?= htmlspecialchars($post['caption']) ?></p>
            <div class="post-actions">
              <span class="post-action">❤️ <?= t('feed.likes', ['count' => $post['likes']]) ?></span>
              <span class="post-action">💬 <?= t('feed.comments', ['count' => $post['comments']]) ?></span>
            </div>
          </article>
        <?php endforeach; ?>
      </div>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
