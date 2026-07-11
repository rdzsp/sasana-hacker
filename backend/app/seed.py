from sqlalchemy.orm import Session

from .models import NewsArticle

ARTICLES = [
    {
        "title": "Teklom Resmikan Jaringan 5G di 10 Kota Besar",
        "summary": "Teklom memperluas jangkauan 5G ke Jakarta, Surabaya, Bandung, Medan, dan enam kota besar lainnya.",
        "body": (
            "Teklom hari ini mengumumkan peluncuran layanan 5G komersial di 10 kota besar "
            "di Indonesia, menandai tonggak penting dalam transformasi digital nasional. "
            "Layanan ini akan tersedia bertahap mulai bulan depan bagi pelanggan pascabayar."
        ),
        "date": "2026-06-02",
        "image_url": None,
    },
    {
        "title": "Paket Internet Rumah Teklom Kini Hadir dengan Kecepatan hingga 1 Gbps",
        "summary": "Paket baru IndiHome Fiber dari Teklom menawarkan kecepatan hingga 1 Gbps untuk pelanggan rumahan.",
        "body": (
            "Menjawab kebutuhan masyarakat akan internet cepat, Teklom meluncurkan paket "
            "fiber optik terbaru dengan kecepatan hingga 1 Gbps. Paket ini tersedia mulai "
            "harga Rp 385.000 per bulan dengan instalasi gratis untuk 1000 pelanggan pertama."
        ),
        "date": "2026-05-20",
        "image_url": None,
    },
    {
        "title": "Pemberitahuan Gangguan Jaringan di Wilayah Jakarta Selatan",
        "summary": "Terjadi gangguan sementara pada layanan seluler di beberapa wilayah Jakarta Selatan akibat pemeliharaan rutin.",
        "body": (
            "Tim teknis Teklom sedang melakukan pemeliharaan rutin pada BTS di wilayah "
            "Jakarta Selatan pada 15 Mei 2026 pukul 01.00 - 04.00 WIB. Pelanggan mungkin "
            "mengalami gangguan sinyal sementara selama periode tersebut. Kami mohon maaf "
            "atas ketidaknyamanan ini."
        ),
        "date": "2026-05-14",
        "image_url": None,
    },
    {
        "title": "Teklom Peduli Salurkan Bantuan Pendidikan Digital ke 50 Sekolah",
        "summary": "Program CSR Teklom Peduli menyalurkan perangkat dan akses internet gratis ke 50 sekolah di daerah 3T.",
        "body": (
            "Sebagai bagian dari komitmen tanggung jawab sosial perusahaan, Teklom "
            "menyalurkan bantuan berupa tablet, router internet, dan akses data gratis "
            "selama satu tahun kepada 50 sekolah di daerah terdepan, terluar, dan tertinggal (3T)."
        ),
        "date": "2026-04-28",
        "image_url": None,
    },
    {
        "title": "Teklom Gandeng Startup Lokal untuk Kembangkan Solusi IoT Pertanian",
        "summary": "Kemitraan strategis dengan startup agritech lokal untuk menghadirkan solusi IoT bagi petani Indonesia.",
        "body": (
            "Teklom mengumumkan kemitraan strategis dengan startup agritech lokal untuk "
            "mengembangkan solusi Internet of Things (IoT) yang membantu petani memantau "
            "kondisi lahan secara real-time melalui jaringan seluler Teklom."
        ),
        "date": "2026-04-10",
        "image_url": None,
    },
]


def seed_news(db: Session) -> None:
    if db.query(NewsArticle).first() is not None:
        return

    for article in ARTICLES:
        db.add(NewsArticle(**article))
    db.commit()
