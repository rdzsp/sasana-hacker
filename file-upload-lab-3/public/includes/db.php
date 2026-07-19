<?php

declare(strict_types=1);

function get_db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }

    // Separate SQLite file from every other lab in SasanaHacker (including
    // Fotoin's and Simpanin's own dbs), stored outside the web-served
    // document root.
    $dbPath = getenv('SQLITE_DB_PATH') ?: '/var/www/data/karirin.db';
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
            cv_filename TEXT NOT NULL DEFAULT ''
        )"
    );

    // A single seeded demo account — same reasoning as Fotoin/Simpanin,
    // this lab isn't about authentication either.
    $seed = $pdo->prepare(
        'INSERT OR IGNORE INTO users (id, username, password, display_name, cv_filename)
         VALUES (1, :username, :password, :display_name, :cv_filename)'
    );
    $seed->execute([
        ':username' => 'putri',
        ':password' => 'putri123',
        ':display_name' => 'Putri Ramadhani',
        ':cv_filename' => '',
    ]);

    return $pdo;
}
