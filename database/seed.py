"""
database/seed.py - Mengisi database dengan data contoh untuk demonstrasi.

Cara menjalankan dari folder eggmarket:
    python -m database.seed          -> isi data contoh jika database masih kosong
    python -m database.seed --reset  -> hapus database & foto lama, lalu isi ulang

Data contoh dimasukkan lewat services (bukan SQL langsung), jadi data
contoh juga melewati validasi yang sama dengan data asli.

Password akun demo:
- diambil dari environment variable EGGMARKET_DEMO_PASSWORD, atau
- jika tidak diatur, dibuat acak lalu ditampilkan SEKALI di terminal.
Jadi tidak ada password yang ditulis langsung di kode.
"""

import os
import secrets
import shutil
import sys

import config
from database import user_repository
from database.db import get_connection, init_db
from database.demo_images import make_egg_image
from services import auth_service, product_service

# Nomor WhatsApp demo memakai awalan 0800 (nomor layanan bebas pulsa),
# sehingga tidak akan nyasar ke WhatsApp orang sungguhan.
DEMO_SELLERS = [
    {
        "name": "Sari Wulandari",
        "email": "sari@eggmarket.test",
        "store_name": "Peternakan Sari Rejeki",
        "whatsapp": "080012340001",
        "address": "Jl. Raya Kanigoro No. 21, Kanigoro",
        "city": "Blitar",
        "description": "Peternakan ayam petelur keluarga sejak 2012. Telur dipanen setiap pagi.",
        "products": [
            ("Telur Ayam Ras Grade A", "Telur Ayam Ras", 27500, "kg", 120,
             "Telur ayam ras ukuran besar, cangkang bersih, dipanen hari ini."),
            ("Telur Ayam Ras Grosir per Peti", "Telur Ayam Ras", 405000, "peti", 15,
             "Satu peti berisi sekitar 15 kg. Cocok untuk warung dan toko kue."),
            ("Telur Omega-3 Premium", "Telur Omega", 34000, "tray", 25,
             "Satu tray berisi 10 butir dari ayam yang diberi pakan kaya omega-3."),
            ("Telur Ayam Ras Retak", "Telur Ayam Ras", 21000, "kg", 0,
             "Telur retak ringan, masih layak masak. Harga lebih hemat."),
        ],
    },
    {
        "name": "Darmo Sutrisno",
        "email": "darmo@eggmarket.test",
        "store_name": "Toko Telur Pak Darmo",
        "whatsapp": "080012340002",
        "address": "Jl. Keputih Tegal No. 8, Sukolilo",
        "city": "Surabaya",
        "description": "Agen telur eceran dan grosir untuk area Surabaya timur.",
        "products": [
            ("Telur Ayam Kampung Asli", "Telur Ayam Kampung", 2500, "butir", 300,
             "Telur ayam kampung dari peternak lokal. Kuning telur lebih pekat."),
            ("Telur Ayam Kampung per Rak", "Telur Ayam Kampung", 72000, "rak", 20,
             "Satu rak berisi 30 butir."),
            ("Telur Ayam Ras Eceran", "Telur Ayam Ras", 2200, "butir", 500,
             "Bisa beli satuan, cocok untuk kebutuhan rumah tangga."),
        ],
    },
    {
        "name": "Rina Kusuma",
        "email": "rina@eggmarket.test",
        "store_name": "Bebek Jaya Farm",
        "whatsapp": "080012340003",
        "address": "Jl. Raya Candi No. 45, Candi",
        "city": "Sidoarjo",
        "description": "Peternakan bebek petelur dan produsen telur asin rumahan.",
        "products": [
            ("Telur Bebek Segar", "Telur Bebek", 3200, "butir", 400,
             "Telur bebek segar, cocok untuk martabak dan jamu."),
            ("Telur Asin Masir", "Telur Asin", 4500, "butir", 150,
             "Diasinkan 14 hari dengan abu gosok. Kuning telur masir dan berminyak."),
            ("Telur Bebek per Rak", "Telur Bebek", 92000, "rak", 8,
             "Satu rak berisi 30 butir. Stok terbatas."),
        ],
    },
    {
        "name": "Agus Prasetyo",
        "email": "agus@eggmarket.test",
        "store_name": "Puyuh Mandiri Malang",
        "whatsapp": "080012340004",
        "address": "Jl. Raya Tlogomas No. 12, Lowokwaru",
        "city": "Malang",
        "description": "Spesialis telur puyuh segar untuk katering dan pedagang sate.",
        "products": [
            ("Telur Puyuh Segar", "Telur Puyuh", 36000, "kg", 60,
             "Sekitar 90-100 butir per kg. Dipanen setiap hari."),
            ("Telur Puyuh per Tray", "Telur Puyuh", 22000, "tray", 40,
             "Satu tray berisi 50 butir."),
            ("Telur Ayam Kampung Pilihan", "Telur Ayam Kampung", 2700, "butir", 5,
             "Telur ayam kampung ukuran seragam. Stok menipis."),
        ],
    },
]


def _demo_password() -> tuple:
    """Kembalikan (password, dibuat_acak?)."""
    password = os.getenv("EGGMARKET_DEMO_PASSWORD")
    if password:
        return password, False
    # 'demo' + 8 karakter acak + angka, agar lolos aturan huruf + angka
    return "demo" + secrets.token_hex(4) + "7", True


def reset_storage() -> None:
    """Hapus file database dan semua foto unggahan."""
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    if config.UPLOAD_DIR.exists():
        shutil.rmtree(config.UPLOAD_DIR)


def seed_demo_data(verbose: bool = True):
    """Isi data contoh HANYA jika belum ada user sama sekali.
    Mengembalikan password demo, atau None jika tidak ada yang diisi."""
    init_db()
    with get_connection() as conn:
        if user_repository.count_users(conn) > 0:
            if verbose:
                print("Database sudah berisi data. Seed dilewati.")
            return None

    password, generated = _demo_password()
    image_seed = 0
    for seller in DEMO_SELLERS:
        form = {**seller, "password": password, "confirm_password": password}
        session = auth_service.register_seller(form)
        for name, category, price, unit, stock, description in seller["products"]:
            image_seed += 1
            product_form = {
                "product_name": name,
                "category": category,
                "price": price,
                "unit": unit,
                "stock": stock,
                "description": description,
            }
            image_bytes = make_egg_image(category, seed=image_seed)
            product_service.create_product(
                session["store_id"], product_form, image_bytes, f"contoh-{image_seed}.png"
            )

    if verbose:
        print("=" * 60)
        print("Data contoh EggMarket berhasil dibuat.")
        print("Akun penjual demo (semua memakai password yang sama):")
        for seller in DEMO_SELLERS:
            print(f"  - {seller['email']}  ({seller['store_name']}, {seller['city']})")
        if generated:
            print(f"Password demo (acak, catat sekarang): {password}")
        else:
            print("Password demo: sesuai EGGMARKET_DEMO_PASSWORD")
        print("=" * 60)
    return password


if __name__ == "__main__":
    if "--reset" in sys.argv:
        reset_storage()
        print("Database dan foto lama dihapus.")
    seed_demo_data()
