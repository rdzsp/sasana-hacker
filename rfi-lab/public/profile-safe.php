<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

if (!is_safe()) {
    http_response_code(404);
    exit;
}

// Fixed: user input never reaches include() at all. `theme` only ever
// selects a KEY into a fixed allowlist of real, known-good local paths —
// there is no string concatenation, no wrapper scheme, and nothing
// resembling a URL, because the include() argument is always one of the
// literal strings on the right-hand side of this array, never anything
// derived from the request. This is the actual fix, independent of the
// allow_url_include php.ini flag: even though this container leaves that
// flag On (it's a single shared setting for the whole process, not
// something that can differ per route), this code path is immune to RFI
// regardless of its value, because nothing here ever treats request data
// as an include() target in the first place.
$themes = [
    'default' => __DIR__ . '/themes/default.php',
    'gelap' => __DIR__ . '/themes/gelap.php',
    'pastel' => __DIR__ . '/themes/pastel.php',
];

$requested = $_GET['theme'] ?? 'default';
$path = $themes[$requested] ?? null;

// Resolved and validated BEFORE any output is sent — setting the status
// code after header.php has already flushed HTML would be a no-op, since
// HTTP headers can't change once the response body has started.
if ($path === null) {
    http_response_code(404);
    exit;
}

$pageTitle = t('profile.heading');
$member = [
    'name' => 'Ayu Ramadhani',
    'tag' => '@ayuramadhani',
    'bio' => 'Suka jalan-jalan, motret senja, dan ngoding pas weekend.',
];

require __DIR__ . '/includes/header.php';
?>
<div class="page">
  <h1><?= htmlspecialchars(t('profile.heading')) ?></h1>
  <p class="page-lead"><?= htmlspecialchars(t('profile.lead')) ?></p>

  <p class="theme-presets-label"><?= htmlspecialchars(t('profile.presetsLabel')) ?></p>
  <div class="theme-presets">
    <a href="profile-safe.php?theme=default">Default</a>
    <a href="profile-safe.php?theme=gelap">Gelap</a>
    <a href="profile-safe.php?theme=pastel">Pastel</a>
  </div>

  <div class="profile-render">
<?php include($path); ?>
  </div>
</div>
<?php require __DIR__ . '/includes/footer.php'; ?>
