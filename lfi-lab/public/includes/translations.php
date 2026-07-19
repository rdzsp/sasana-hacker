<?php

declare(strict_types=1);

const DEFAULT_LANG = 'en';

// Same approach as the other PHP monolith labs (e.g. Fotoin) — only UI
// chrome is translated, article content itself is Indonesian either way.
$TRANSLATIONS = [
    'en' => [
        'bar.label' => 'SasanaHacker Lab · LFI',
        'bar.back' => '← Back to SasanaHacker',
        'nav.home' => 'Home',
        'footer' => '© {year} Bacain. This is a fictional app created for security training purposes only.',
        'home.heading' => 'Bacain',
        'home.lead' => 'Berita ringkas, dibahas tuntas.',
        'home.readMore' => 'Read article →',
        'footer.internal' => 'Editorial preview (internal)',
    ],
    'id' => [
        'bar.label' => 'Lab SasanaHacker · LFI',
        'bar.back' => '← Kembali ke SasanaHacker',
        'nav.home' => 'Beranda',
        'footer' => '© {year} Bacain. Ini adalah aplikasi fiktif yang dibuat khusus untuk keperluan pelatihan keamanan siber.',
        'home.heading' => 'Bacain',
        'home.lead' => 'Berita ringkas, dibahas tuntas.',
        'home.readMore' => 'Baca artikel →',
        'footer.internal' => 'Pratinjau redaksi (internal)',
    ],
];
