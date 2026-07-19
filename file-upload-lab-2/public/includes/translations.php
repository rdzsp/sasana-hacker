<?php

declare(strict_types=1);

const DEFAULT_LANG = 'en';

// Same approach as the other Flask/PHP monolith labs — only UI chrome is
// translated.
$TRANSLATIONS = [
    'en' => [
        'bar.label' => 'SasanaHacker Lab · File Upload (Simpanin)',
        'bar.back' => '← Back to SasanaHacker',
        'nav.gallery' => 'My Gallery',
        'nav.logout' => 'Log out',
        'nav.login' => 'Log in',
        'footer' => '© {year} Simpanin. This is a fictional app created for security training purposes only.',
        'login.heading' => 'Log in to Simpanin',
        'login.lead' => 'Back up your photos, safe and always within reach.',
        'login.usernameLabel' => 'Username',
        'login.passwordLabel' => 'Password',
        'login.submit' => 'Log in',
        'login.error' => 'Invalid username or password.',
        'login.demoHeading' => 'Demo account',
        'gallery.heading' => 'My Gallery',
        'gallery.lead' => 'Every photo you back up here is only ever visible to you.',
        'gallery.empty' => 'No photos yet — upload your first one below.',
        'gallery.uploadLabel' => 'Back up a new photo',
        'gallery.uploadHint' => 'Only image files are accepted.',
        'gallery.uploadSubmit' => 'Upload',
        'gallery.uploadError' => 'That file doesn\'t look like an image.',
    ],
    'id' => [
        'bar.label' => 'Lab SasanaHacker · File Upload (Simpanin)',
        'bar.back' => '← Kembali ke SasanaHacker',
        'nav.gallery' => 'Galeri Saya',
        'nav.logout' => 'Keluar',
        'nav.login' => 'Masuk',
        'footer' => '© {year} Simpanin. Ini adalah aplikasi fiktif yang dibuat khusus untuk keperluan pelatihan keamanan siber.',
        'login.heading' => 'Masuk ke Simpanin',
        'login.lead' => 'Cadangkan fotomu, aman dan selalu bisa diakses.',
        'login.usernameLabel' => 'Nama pengguna',
        'login.passwordLabel' => 'Kata sandi',
        'login.submit' => 'Masuk',
        'login.error' => 'Nama pengguna atau kata sandi salah.',
        'login.demoHeading' => 'Akun demo',
        'gallery.heading' => 'Galeri Saya',
        'gallery.lead' => 'Setiap foto yang kamu cadangkan di sini cuma bisa dilihat kamu sendiri.',
        'gallery.empty' => 'Belum ada foto — unggah yang pertama di bawah ini.',
        'gallery.uploadLabel' => 'Cadangkan foto baru',
        'gallery.uploadHint' => 'Cuma file gambar yang diterima.',
        'gallery.uploadSubmit' => 'Unggah',
        'gallery.uploadError' => 'File itu kelihatannya bukan gambar.',
    ],
];
