<?php

declare(strict_types=1);

require_once __DIR__ . '/includes/bootstrap.php';

$user = require_login();

// Blocks known server-side script extensions by name -- this is what
// stops the straightforward "upload shell.php, browse to it" attack the
// other three File Upload labs demonstrate.
const BLOCKED_EXTENSIONS = [
    'php', 'php3', 'php4', 'php5', 'php7', 'phtml', 'pht', 'phar',
    'asp', 'aspx', 'jsp', 'jspx', 'cgi', 'pl', 'py', 'sh', 'exe',
];

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['image']) && $_FILES['image']['error'] === UPLOAD_ERR_OK) {
    // Intentionally vulnerable: PHP itself already reduces the classic
    // $_FILES[...]['name'] down to a basename before this code ever runs
    // (has done since a fix for an old CVE) -- "../" sequences never
    // survive in it no matter what. 'full_path' is a *different* field
    // (added in PHP 8.1, meant for reconstructing relative paths from
    // folder uploads via <input webkitdirectory>) that deliberately
    // preserves whatever raw path string the client actually sent,
    // traversal sequences included. Using it here instead of 'name' is
    // the realistic mistake this lab models: a developer who wants "the
    // original path" reaches for full_path without realizing it comes
    // with none of the sanitization 'name' has always had.
    $originalPath = $_FILES['image']['full_path'] ?? $_FILES['image']['name'];
    $extension = strtolower(pathinfo($originalPath, PATHINFO_EXTENSION));

    if (in_array($extension, BLOCKED_EXTENSIONS, true)) {
        $_SESSION['upload_error'] = true;
    } else {
        // The blocklist above only ever looks at pathinfo()'s
        // "extension" component -- nothing about the rest of the path --
        // and $originalPath is used completely as-is to build the
        // destination below, with no sanitization and no renaming, so
        // any "../" in it is honored by the filesystem exactly like it
        // would be from a shell.
        //
        // A path with no extension at all -- "../../.ssh/authorized_keys"
        // -- never matches anything in BLOCKED_EXTENSIONS (there's
        // nothing after a final "." to even check), and its "../" climbs
        // straight out of uploads/. From this file's location
        // (/var/www/html/uploads/), two levels up is /var/www/ --
        // www-data's home directory (see this lab's Dockerfile) --
        // landing the "photo" at exactly /var/www/.ssh/authorized_keys
        // instead. No PHP ever needs to execute for this to be full RCE:
        // it's an SSH login away.
        $filename = $originalPath;
        $destination = __DIR__ . '/uploads/' . $filename;
        move_uploaded_file($_FILES['image']['tmp_name'], $destination);

        $stmt = get_db()->prepare('INSERT INTO photos (user_id, filename, uploaded_at) VALUES (?, ?, ?)');
        $stmt->execute([$user['id'], $filename, date('c')]);
    }
}

header('Location: gallery.php');
exit;
