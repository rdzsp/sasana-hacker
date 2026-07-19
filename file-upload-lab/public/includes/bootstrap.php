<?php

declare(strict_types=1);

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/translations.php';

session_start();

function get_lang(): string
{
    global $TRANSLATIONS;
    // Mirrors the main SasanaHacker React app's active language, same
    // mechanism as the other Flask monolith labs.
    $lang = $_COOKIE['sasanahacker_lang'] ?? DEFAULT_LANG;
    return isset($TRANSLATIONS[$lang]) ? $lang : DEFAULT_LANG;
}

function t(string $key, array $params = []): string
{
    global $TRANSLATIONS;
    $lang = get_lang();
    $text = $TRANSLATIONS[$lang][$key] ?? $TRANSLATIONS[DEFAULT_LANG][$key] ?? $key;
    foreach ($params as $name => $value) {
        $text = str_replace('{' . $name . '}', (string) $value, $text);
    }
    return $text;
}

function current_user(): ?array
{
    if (empty($_SESSION['user_id'])) {
        return null;
    }
    $stmt = get_db()->prepare('SELECT * FROM users WHERE id = ?');
    $stmt->execute([$_SESSION['user_id']]);
    $user = $stmt->fetch(PDO::FETCH_ASSOC);
    return $user !== false ? $user : null;
}

function require_login(): array
{
    $user = current_user();
    if ($user === null) {
        header('Location: login.php');
        exit;
    }
    return $user;
}
