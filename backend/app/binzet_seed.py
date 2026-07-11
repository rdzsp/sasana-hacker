from sqlalchemy.orm import Session

from .binzet_models import BinzetNewsArticle, BinzetUser

USERS = [
    {
        "username": "victim",
        "email": "victim@binzet.id",
        "password": "victim123",
        "role": "victim",
    },
    {
        "username": "attacker",
        "email": "attacker@binzet.id",
        "password": "attacker123",
        "role": "attacker",
    },
]

ARTICLES = [
    {
        "title": "Binzet Luncurkan Fitur Marketplace untuk Kreator Lokal",
        "summary": "Fitur baru memungkinkan kreator lokal menjual produk digital langsung di platform Binzet.",
        "body": (
            "Binzet resmi meluncurkan fitur marketplace yang memungkinkan kreator "
            "lokal memasarkan produk digital seperti preset, template, dan konten "
            "premium langsung kepada pengikut mereka di platform Binzet."
        ),
        "date": "2026-06-10",
        "image_url": None,
    },
    {
        "title": "Binzet Umumkan Kemitraan dengan Bank Digital Nusantara",
        "summary": "Kemitraan ini menghadirkan pembayaran instan bagi pengguna Binzet.",
        "body": (
            "Melalui kemitraan strategis dengan Bank Digital Nusantara, pengguna "
            "Binzet kini dapat melakukan pembayaran dan penarikan dana secara "
            "instan tanpa biaya admin tambahan."
        ),
        "date": "2026-05-28",
        "image_url": None,
    },
    {
        "title": "Pembaruan Keamanan: Binzet Perkuat Enkripsi Data Pengguna",
        "summary": "Binzet mengumumkan peningkatan enkripsi end-to-end untuk seluruh pesan pengguna.",
        "body": (
            "Sebagai bagian dari komitmen keamanan data, Binzet meningkatkan "
            "standar enkripsi end-to-end pada seluruh fitur perpesanan dan "
            "penyimpanan data penggunanya."
        ),
        "date": "2026-05-15",
        "image_url": None,
    },
    {
        "title": "Binzet Rilis Aplikasi Mobile Versi Terbaru",
        "summary": "Versi terbaru membawa antarmuka baru dan peningkatan performa.",
        "body": (
            "Aplikasi mobile Binzet versi terbaru kini hadir dengan antarmuka "
            "yang lebih segar, waktu buka aplikasi yang lebih cepat, dan "
            "dukungan mode gelap penuh."
        ),
        "date": "2026-04-30",
        "image_url": None,
    },
    {
        "title": "Binzet Gelar Kompetisi Startup untuk UMKM",
        "summary": "Kompetisi tahunan ini menawarkan pendanaan awal bagi UMKM digital terbaik.",
        "body": (
            "Binzet kembali menggelar kompetisi tahunan bagi pelaku UMKM digital, "
            "dengan hadiah berupa pendanaan awal dan pendampingan bisnis selama "
            "enam bulan bagi para pemenang."
        ),
        "date": "2026-04-12",
        "image_url": None,
    },
]


def seed_binzet(db: Session) -> None:
    if db.query(BinzetUser).first() is None:
        for user in USERS:
            db.add(BinzetUser(**user))
        db.commit()

    if db.query(BinzetNewsArticle).first() is None:
        for article in ARTICLES:
            db.add(BinzetNewsArticle(**article))
        db.commit()
