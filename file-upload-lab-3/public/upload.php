<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['cv']) && $_FILES['cv']['error'] === UPLOAD_ERR_OK) {
    // Intentionally vulnerable, same underlying flaw as Fotoin: zero
    // validation of any kind on the uploaded file -- no extension
    // allowlist, no MIME/content check, original filename (and therefore
    // extension) kept as-is via basename(). A file named shell.php is
    // saved as shell.php, and Apache still executes any .php file under
    // the document root regardless of which subdirectory it's in.
    //
    // What's different from Fotoin/Simpanin: this app never links back
    // to the file anywhere in its own HTML (see application.php -- the
    // only thing rendered is a plain yes/no "CV on file" status, no
    // filename, no <a>/<img>). Finding uploads/cv/<filename> means
    // discovering the uploads/ directory itself first (nothing in this
    // site's nav points at it, so that means directory brute-forcing),
    // then relying on directory listing being enabled there (see the
    // Apache config in this lab's Dockerfile) to see what's actually
    // inside it -- including the cv/ subdirectory and every file in it.
    $filename = basename($_FILES['cv']['name']);
    $destination = __DIR__ . '/uploads/cv/' . $filename;
    move_uploaded_file($_FILES['cv']['tmp_name'], $destination);

    $stmt = get_db()->prepare('UPDATE users SET cv_filename = ? WHERE id = ?');
    $stmt->execute([$filename, $user['id']]);
    $_SESSION['upload_success'] = true;
}

header('Location: application.php');
exit;
