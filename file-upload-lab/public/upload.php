<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['avatar']) && $_FILES['avatar']['error'] === UPLOAD_ERR_OK) {
    // Intentionally vulnerable: the only thing done to the uploaded
    // file's name is basename() — which strips directory components (so
    // "../../etc/passwd" can't be used to escape this folder) but does
    // NOTHING about the file's extension or actual content. There is no
    // allowlist of permitted extensions, no MIME-type check, no
    // inspection of the file's magic bytes, and no re-encoding of the
    // "photo" before it's saved. A file named shell.php is saved as
    // shell.php, directly inside uploads/ — a directory Apache serves
    // (and, because it's still under the document root, executes PHP
    // from) exactly like any other part of this site. Browsing straight
    // to uploads/shell.php runs it.
    $filename = basename($_FILES['avatar']['name']);
    $destination = __DIR__ . '/uploads/' . $filename;
    move_uploaded_file($_FILES['avatar']['tmp_name'], $destination);

    $stmt = get_db()->prepare('UPDATE users SET avatar = ? WHERE id = ?');
    $stmt->execute([$filename, $user['id']]);
}

header('Location: profile.php');
exit;
