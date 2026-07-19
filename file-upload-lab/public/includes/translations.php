<?php

declare(strict_types=1);

const DEFAULT_LANG = 'en';

// Same approach as the Flask monolith labs' translations.py — only UI
// chrome is translated.
$TRANSLATIONS = [
    'en' => [
        'bar.label' => 'SasanaHacker Lab · File Upload',
        'bar.back' => '← Back to SasanaHacker',
        'nav.feed' => 'Feed',
        'nav.profile' => 'Profile',
        'nav.logout' => 'Log out',
        'nav.login' => 'Log in',
        'footer' => '© {year} Fotoin. This is a fictional app created for security training purposes only.',
        'login.heading' => 'Log in to Fotoin',
        'login.lead' => 'Share your moments with friends.',
        'login.usernameLabel' => 'Username',
        'login.passwordLabel' => 'Password',
        'login.submit' => 'Log in',
        'login.error' => 'Invalid username or password.',
        'login.demoHeading' => 'Demo account',
        'feed.heading' => 'Your Feed',
        'feed.likes' => '{count} likes',
        'feed.comments' => '{count} comments',
        'profile.heading' => 'My Profile',
        'profile.avatarHeading' => 'Profile photo',
        'profile.uploadLabel' => 'Upload a new photo',
        'profile.uploadSubmit' => 'Upload',
    ],
    'id' => [
        'bar.label' => 'Lab SasanaHacker · File Upload',
        'bar.back' => '← Kembali ke SasanaHacker',
        'nav.feed' => 'Beranda',
        'nav.profile' => 'Profil',
        'nav.logout' => 'Keluar',
        'nav.login' => 'Masuk',
        'footer' => '© {year} Fotoin. Ini adalah aplikasi fiktif yang dibuat khusus untuk keperluan pelatihan keamanan siber.',
        'login.heading' => 'Masuk ke Fotoin',
        'login.lead' => 'Bagikan momenmu bersama teman-teman.',
        'login.usernameLabel' => 'Nama pengguna',
        'login.passwordLabel' => 'Kata sandi',
        'login.submit' => 'Masuk',
        'login.error' => 'Nama pengguna atau kata sandi salah.',
        'login.demoHeading' => 'Akun demo',
        'feed.heading' => 'Beranda Kamu',
        'feed.likes' => '{count} suka',
        'feed.comments' => '{count} komentar',
        'profile.heading' => 'Profil Saya',
        'profile.avatarHeading' => 'Foto profil',
        'profile.uploadLabel' => 'Unggah foto baru',
        'profile.uploadSubmit' => 'Unggah',
    ],
];
