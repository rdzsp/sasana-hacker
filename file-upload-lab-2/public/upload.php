<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['photo']) && $_FILES['photo']['error'] === UPLOAD_ERR_OK) {
    $file = $_FILES['photo'];

    // Intentionally vulnerable: the only check here is against
    // $_FILES['photo']['type'] -- which PHP populates directly from the
    // Content-Type header the CLIENT sent for this part of the multipart
    // request. That header is just a form field the browser (or curl, or
    // Burp) chooses freely; it is never derived from the file's actual
    // bytes on the server side. A request whose file is a working PHP
    // webshell, but whose Content-Type for that part is forged as
    // "image/png", sails straight through this "validation" — e.g.
    //   curl -F "photo=@shell.php;type=image/png" .../upload.php
    // The filename (and therefore its .php extension) is untouched by
    // this check, so the file still lands in uploads/ as shell.php and
    // Apache still executes it. A real fix has to look at the file's
    // actual content (magic bytes via finfo/getimagesize(), or
    // re-encoding it through an image library), never a client-supplied
    // header.
    if (str_starts_with($file['type'], 'image/')) {
        $filename = time() . '-' . basename($file['name']);
        $destination = __DIR__ . '/uploads/' . $filename;
        move_uploaded_file($file['tmp_name'], $destination);

        $stmt = get_db()->prepare('INSERT INTO photos (user_id, filename, uploaded_at) VALUES (?, ?, ?)');
        $stmt->execute([$user['id'], $filename, date('c')]);
    } else {
        $_SESSION['upload_error'] = true;
    }
}

header('Location: gallery.php');
exit;
