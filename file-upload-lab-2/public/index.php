<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

header('Location: ' . (current_user() !== null ? 'gallery.php' : 'login.php'));
exit;
