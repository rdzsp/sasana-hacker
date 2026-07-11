export interface NewsItem {
  id: string
  title: string
  summary: string
}

export const NEWS: NewsItem[] = [
  {
    id: 'n1',
    title: 'MyRebuplik Buka Kanal Aspirasi Warga di 10 Kota',
    summary: 'Warga kini bisa mengirim laporan dan aspirasi langsung melalui platform MyRebuplik.',
  },
  {
    id: 'n2',
    title: 'Diskusi Publik: Anggaran Daerah 2026',
    summary: 'Forum warga membahas prioritas anggaran daerah untuk tahun mendatang.',
  },
  {
    id: 'n3',
    title: 'Komunitas Lokal Gelar Gotong Royong Akhir Pekan',
    summary: 'Ratusan warga berpartisipasi dalam kegiatan bersih-bersih lingkungan.',
  },
  {
    id: 'n4',
    title: 'MyRebuplik Luncurkan Fitur Polling Warga',
    summary: 'Fitur baru memungkinkan warga memberikan suara pada isu-isu lokal.',
  },
  {
    id: 'n5',
    title: 'Wawancara: Menjaga Ruang Digital yang Aman untuk Warga',
    summary: 'Tim keamanan MyRebuplik berbagi cerita di balik layar platform ini.',
  },
]
