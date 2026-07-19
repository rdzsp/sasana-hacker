<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();
$pageTitle = t('jobs.heading');

// Decorative only, same "everything else is gimmick" pattern as the other
// SasanaHacker labs: the "Apply" badge is a plain <span>, not a link or a
// form -- there's no working apply flow here. The one real, functional
// (and vulnerable) feature in this lab lives on application.php — see
// upload.php for the sink.
$jobs = [
    ['title' => 'Frontend Developer', 'company' => 'Nusantara Digital', 'location' => 'Jakarta', 'type' => 'Full-time'],
    ['title' => 'Data Analyst', 'company' => 'Cipta Analitika', 'location' => 'Bandung', 'type' => 'Full-time'],
    ['title' => 'UI/UX Designer', 'company' => 'Rancang Studio', 'location' => 'Remote', 'type' => 'Contract'],
];

require __DIR__ . '/includes/header.php';
?>
    <section class="page">
      <h1><?= t('jobs.heading') ?></h1>

      <div class="job-list">
        <?php foreach ($jobs as $job): ?>
          <article class="job-card">
            <h3><?= htmlspecialchars($job['title']) ?></h3>
            <p class="job-meta"><?= htmlspecialchars($job['company']) ?> &middot; <?= htmlspecialchars($job['location']) ?> &middot; <?= htmlspecialchars($job['type']) ?></p>
            <span class="job-apply-btn"><?= t('jobs.apply') ?></span>
          </article>
        <?php endforeach; ?>
      </div>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
