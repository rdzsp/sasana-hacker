<?php

declare(strict_types=1);

require_once __DIR__ . '/translations.php';

function get_lang(): string
{
    global $TRANSLATIONS;
    // Mirrors the main SasanaHacker React app's active language, same
    // mechanism as the other monolith labs.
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

// True when this request came in through the /labs-safe/... nginx
// location rather than /labs/... — same X-Script-Name convention the
// Flask monolith labs (e.g. path-traversal-lab-1) use, just read
// directly from $_SERVER here instead of Werkzeug's request.script_root.
// Lets shared pages link to the patched *-safe.php scripts instead of
// the vulnerable ones.
function is_safe(): bool
{
    return str_starts_with($_SERVER['HTTP_X_SCRIPT_NAME'] ?? '', '/labs-safe');
}
