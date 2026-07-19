<?php

declare(strict_types=1);

function get_db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }

    // Separate SQLite file from every other lab in SasanaHacker (including
    // Fotoin's own db), stored outside the web-served document root.
    $dbPath = getenv('SQLITE_DB_PATH') ?: '/var/www/data/simpanin.db';
    $dir = dirname($dbPath);
    if (!is_dir($dir)) {
        mkdir($dir, 0775, true);
    }

    $pdo = new PDO('sqlite:' . $dbPath);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            display_name TEXT NOT NULL
        )"
    );
    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            uploaded_at TEXT NOT NULL
        )"
    );

    // A single seeded demo account — same reasoning as Fotoin, this lab
    // isn't about authentication either.
    $seed = $pdo->prepare(
        'INSERT OR IGNORE INTO users (id, username, password, display_name)
         VALUES (1, :username, :password, :display_name)'
    );
    $seed->execute([
        ':username' => 'budi',
        ':password' => 'budi123',
        ':display_name' => 'Budi Santoso',
    ]);

    return $pdo;
}
