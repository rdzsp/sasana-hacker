<?php

declare(strict_types=1);

const DEFAULT_LANG = 'en';

// Same approach as the other Flask/PHP monolith labs — only UI chrome is
// translated.
$TRANSLATIONS = [
    'en' => [
        'bar.label' => 'SasanaHacker Lab · File Upload (Pajangin)',
        'bar.back' => '← Back to SasanaHacker',
        'nav.gallery' => 'My Gallery',
        'nav.logout' => 'Log out',
        'nav.login' => 'Log in',
        'footer' => '© {year} Pajangin. This is a fictional app created for security training purposes only.',
        'login.heading' => 'Log in to Pajangin',
        'login.lead' => 'Show your work off to the world.',
        'login.usernameLabel' => 'Username',
        'login.passwordLabel' => 'Password',
        'login.submit' => 'Log in',
        'login.error' => 'Invalid username or password.',
        'login.demoHeading' => 'Demo account',
        'gallery.heading' => 'My Gallery',
        'gallery.lead' => 'Upload the images you want to showcase on your portfolio.',
        'gallery.empty' => 'No images yet — upload your first one below.',
        'gallery.uploadLabel' => 'Upload a new image',
        'gallery.uploadHint' => 'Accepted formats: jpg, png, gif, and similar image files.',
        'gallery.uploadSubmit' => 'Upload',
        'gallery.uploadError' => 'That file type isn\'t allowed.',
    ],
    'id' => [
        'bar.label' => 'Lab SasanaHacker · File Upload (Pajangin)',
        'bar.back' => '← Kembali ke SasanaHacker',
        'nav.gallery' => 'Galeri Saya',
        'nav.logout' => 'Keluar',
        'nav.login' => 'Masuk',
        'footer' => '© {year} Pajangin. Ini adalah aplikasi fiktif yang dibuat khusus untuk keperluan pelatihan keamanan siber.',
        'login.heading' => 'Masuk ke Pajangin',
        'login.lead' => 'Pamerkan karyamu ke dunia.',
        'login.usernameLabel' => 'Nama pengguna',
        'login.passwordLabel' => 'Kata sandi',
        'login.submit' => 'Masuk',
        'login.error' => 'Nama pengguna atau kata sandi salah.',
        'login.demoHeading' => 'Akun demo',
        'gallery.heading' => 'Galeri Saya',
        'gallery.lead' => 'Unggah gambar yang mau kamu pajang di portofolio.',
        'gallery.empty' => 'Belum ada gambar — unggah yang pertama di bawah ini.',
        'gallery.uploadLabel' => 'Unggah gambar baru',
        'gallery.uploadHint' => 'Format yang diterima: jpg, png, gif, dan sejenisnya.',
        'gallery.uploadSubmit' => 'Unggah',
        'gallery.uploadError' => 'Jenis file itu tidak diizinkan.',
    ],
];
