<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

if (current_user() !== null) {
    header('Location: gallery.php');
    exit;
}

$error = false;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    $stmt = get_db()->prepare('SELECT * FROM users WHERE username = ?');
    $stmt->execute([$username]);
    $row = $stmt->fetch(PDO::FETCH_ASSOC);

    if ($row !== false && hash_equals($row['password'], $password)) {
        session_regenerate_id(true);
        $_SESSION['user_id'] = $row['id'];
        header('Location: gallery.php');
        exit;
    }
    $error = true;
}

$user = null;
$pageTitle = t('login.heading');
require __DIR__ . '/includes/header.php';
?>
    <section class="page page-narrow">
      <h1><?= t('login.heading') ?></h1>
      <p class="page-lead"><?= t('login.lead') ?></p>

      <form method="post" class="login-form">
        <label for="username"><?= t('login.usernameLabel') ?></label>
        <input type="text" id="username" name="username" autocomplete="username" required>

        <label for="password"><?= t('login.passwordLabel') ?></label>
        <input type="password" id="password" name="password" autocomplete="current-password" required>

        <?php if ($error): ?>
          <p class="form-error"><?= t('login.error') ?></p>
        <?php endif; ?>

        <button type="submit" class="cta"><?= t('login.submit') ?></button>
      </form>

      <div class="demo-credentials">
        <h2><?= t('login.demoHeading') ?></h2>
        <p class="hook-field-label"><?= t('login.usernameLabel') ?></p>
        <pre>rizky</pre>
        <p class="hook-field-label"><?= t('login.passwordLabel') ?></p>
        <pre>rizky123</pre>
      </div>
    </section>
<?php require __DIR__ . '/includes/footer.php'; ?>
