<?php

declare(strict_types=1);

require_once __DIR__ . '/translations.php';

function get_lang(): string
{
    global $TRANSLATIONS;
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
