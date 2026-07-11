from sqlalchemy.orm import Session

from .tiketin_models import TiketinComment, TiketinTicket, TiketinUser

USERS = [
    {
        "username": "customer",
        "password": "customer123",
        "display_name": "Rina Kartika",
        "role": "customer",
    },
    {
        "username": "admin",
        "password": "admin123",
        "display_name": "Admin Tiketin",
        "role": "admin",
    },
]

# Ticket #1 is the one real, clickable ticket on both the customer and admin
# side. Tickets #2-#3 also belong to "customer" but are gimmick/inert in the
# UI. Tickets #4-#7 belong to other fictional customers, visible only in the
# admin ticket list, also gimmick/inert.
TICKETS = [
    {
        "customer_username": "customer",
        "customer_display_name": "Rina Kartika",
        "subject": "Tidak bisa login setelah update aplikasi",
        "status": "open",
    },
    {
        "customer_username": "customer",
        "customer_display_name": "Rina Kartika",
        "subject": "Bagaimana cara reset password?",
        "status": "closed",
    },
    {
        "customer_username": "customer",
        "customer_display_name": "Rina Kartika",
        "subject": "Request fitur dark mode",
        "status": "open",
    },
    {
        "customer_username": "dedi.setiawan",
        "customer_display_name": "Dedi Setiawan",
        "subject": "Pembayaran saya belum masuk ke akun",
        "status": "open",
    },
    {
        "customer_username": "maya.anggraini",
        "customer_display_name": "Maya Anggraini",
        "subject": "Tidak bisa upload dokumen verifikasi",
        "status": "open",
    },
    {
        "customer_username": "fajar.nugroho",
        "customer_display_name": "Fajar Nugroho",
        "subject": "Akun saya tiba-tiba ke-suspend",
        "status": "closed",
    },
    {
        "customer_username": "siti.rahma",
        "customer_display_name": "Siti Rahma",
        "subject": "Bagaimana cara upgrade paket langganan?",
        "status": "open",
    },
]

TICKET_1_COMMENTS = [
    {
        "author_username": "customer",
        "author_role": "customer",
        "body": (
            "Halo min, sejak update kemarin saya tidak bisa login ke aplikasi. "
            "Muncul error terus setiap saya coba masuk."
        ),
    },
    {
        "author_username": "admin",
        "author_role": "admin",
        "body": (
            "Halo Kak Rina, terima kasih sudah melapor. Bisa kirimkan detail "
            "pesan error yang muncul agar tim kami bisa bantu cek lebih lanjut?"
        ),
    },
]


def seed_tiketin(db: Session) -> None:
    if db.query(TiketinUser).first() is None:
        for user in USERS:
            db.add(TiketinUser(**user))
        db.commit()

    if db.query(TiketinTicket).first() is None:
        created_ids = []
        for ticket in TICKETS:
            row = TiketinTicket(created_at="2026-06-01T09:00:00+00:00", **ticket)
            db.add(row)
            db.flush()
            created_ids.append(row.id)
        db.commit()

        first_ticket_id = created_ids[0]
        for i, comment in enumerate(TICKET_1_COMMENTS):
            db.add(
                TiketinComment(
                    ticket_id=first_ticket_id,
                    created_at=f"2026-06-0{i + 2}T10:00:00+00:00",
                    **comment,
                )
            )
        db.commit()
