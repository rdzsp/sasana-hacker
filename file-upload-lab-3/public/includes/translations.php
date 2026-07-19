<?php

declare(strict_types=1);

const DEFAULT_LANG = 'en';

// Same approach as the other Flask/PHP monolith labs — only UI chrome is
// translated.
$TRANSLATIONS = [
    'en' => [
        'bar.label' => 'SasanaHacker Lab · File Upload (Karirin)',
        'bar.back' => '← Back to SasanaHacker',
        'nav.jobs' => 'Job Listings',
        'nav.application' => 'My CV',
        'nav.logout' => 'Log out',
        'nav.login' => 'Log in',
        'footer' => '© {year} Karirin. This is a fictional app created for security training purposes only.',
        'login.heading' => 'Log in to Karirin',
        'login.lead' => 'Find your next career move.',
        'login.usernameLabel' => 'Username',
        'login.passwordLabel' => 'Password',
        'login.submit' => 'Log in',
        'login.error' => 'Invalid username or password.',
        'login.demoHeading' => 'Demo account',
        'jobs.heading' => 'Job Listings',
        'jobs.apply' => 'Apply',
        'application.heading' => 'My CV',
        'application.lead' => 'Keep your CV up to date so recruiters always see your latest experience.',
        'application.cvOnFile' => 'A CV is on file for your profile.',
        'application.cvMissing' => 'You haven\'t uploaded a CV yet.',
        'application.uploadSubmit' => 'Upload CV',
        'application.uploadSuccess' => 'Your CV was submitted successfully.',
    ],
    'id' => [
        'bar.label' => 'Lab SasanaHacker · File Upload (Karirin)',
        'bar.back' => '← Kembali ke SasanaHacker',
        'nav.jobs' => 'Lowongan Kerja',
        'nav.application' => 'CV Saya',
        'nav.logout' => 'Keluar',
        'nav.login' => 'Masuk',
        'footer' => '© {year} Karirin. Ini adalah aplikasi fiktif yang dibuat khusus untuk keperluan pelatihan keamanan siber.',
        'login.heading' => 'Masuk ke Karirin',
        'login.lead' => 'Temukan langkah karir berikutnya.',
        'login.usernameLabel' => 'Nama pengguna',
        'login.passwordLabel' => 'Kata sandi',
        'login.submit' => 'Masuk',
        'login.error' => 'Nama pengguna atau kata sandi salah.',
        'login.demoHeading' => 'Akun demo',
        'jobs.heading' => 'Lowongan Kerja',
        'jobs.apply' => 'Lamar',
        'application.heading' => 'CV Saya',
        'application.lead' => 'Selalu perbarui CV kamu biar recruiter lihat pengalaman terbarumu.',
        'application.cvOnFile' => 'CV sudah tersimpan di profil kamu.',
        'application.cvMissing' => 'Kamu belum unggah CV.',
        'application.uploadSubmit' => 'Unggah CV',
        'application.uploadSuccess' => 'CV kamu berhasil dikirim.',
    ],
];
