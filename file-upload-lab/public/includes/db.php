<?php

declare(strict_types=1);

function get_db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }

    // Separate SQLite file from every other lab in SasanaHacker, stored
    // outside the web-served document root (unlike uploads/, which is
    // intentionally inside it).
    $dbPath = getenv('SQLITE_DB_PATH') ?: '/var/www/data/fotoin.db';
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
            display_name TEXT NOT NULL,
            bio TEXT NOT NULL DEFAULT '',
            avatar TEXT NOT NULL DEFAULT ''
        )"
    );

    // A single seeded demo account — this lab isn't about authentication,
    // it's about what happens to a file once it's uploaded, so one
    // account (rather than the victim/attacker pairs other labs use) is
    // enough.
    $seed = $pdo->prepare(
        'INSERT OR IGNORE INTO users (id, username, password, display_name, bio, avatar)
         VALUES (1, :username, :password, :display_name, :bio, :avatar)'
    );
    $seed->execute([
        ':username' => 'sarah',
        ':password' => 'sarah123',
        ':display_name' => 'Sarah Amelia',
        ':bio' => 'Motret senja & kucing tetangga tiap sore 🌇🐈',
        ':avatar' => '',
    ]);

    return $pdo;
}
