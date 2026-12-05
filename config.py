"""
config.py - Semua pengaturan aplikasi EggMarket dikumpulkan di sini.

Kenapa dipusatkan? Supaya kalau mau mengubah sesuatu (misalnya batas ukuran
foto atau daftar kategori), kamu cukup mengubah satu file ini saja.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Lokasi folder dan file
# ---------------------------------------------------------------------------
# BASE_DIR = folder tempat file config.py ini berada (folder utama project).
BASE_DIR = Path(__file__).resolve().parent

# STORAGE_DIR = tempat menyimpan database dan foto.
# Bawaannya folder project. Bisa diganti lewat environment variable
# EGGMARKET_DATA_DIR, berguna saat deploy ke server yang punya disk permanen.
STORAGE_DIR = Path(os.getenv("EGGMARKET_DATA_DIR", str(BASE_DIR))).resolve()

DB_PATH = STORAGE_DIR / "data" / "eggmarket.db"
UPLOAD_DIR = STORAGE_DIR / "uploads" / "products"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"

ASSETS_DIR = BASE_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "images" / "logo.png"
PLACEHOLDER_IMAGE = ASSETS_DIR / "images" / "placeholder.png"
CSS_PATH = ASSETS_DIR / "styles" / "main.css"

# ---------------------------------------------------------------------------
# 2. Data pilihan (dipakai di form dan filter)
# ---------------------------------------------------------------------------
CATEGORIES = [
    "Telur Ayam Ras",
    "Telur Ayam Kampung",
    "Telur Bebek",
    "Telur Puyuh",
    "Telur Asin",
    "Telur Omega",
    "Lainnya",
]

# Satuan juga dikunci di database (lihat CHECK di schema.sql).
UNITS = ["butir", "kg", "rak", "tray", "peti"]

# Pilihan urutan di Marketplace. Kiri = teks yang dilihat pengguna,
# kanan = potongan SQL yang aman karena ditulis oleh kita, bukan pengguna.
SORT_OPTIONS = {
    "Terbaru": "p.created_at DESC, p.id DESC",
    "Harga termurah": "p.price ASC, p.id DESC",
    "Harga termahal": "p.price DESC, p.id DESC",
    "Nama A-Z": "p.product_name COLLATE NOCASE ASC",
}

# ---------------------------------------------------------------------------
# 3. Batas-batas validasi
# ---------------------------------------------------------------------------
NAME_LEN = (2, 100)
STORE_NAME_LEN = (3, 80)
ADDRESS_LEN = (10, 255)
CITY_LEN = (3, 60)
PRODUCT_NAME_LEN = (3, 100)
DESCRIPTION_MAX = 1000
PASSWORD_LEN = (8, 128)
PRICE_RANGE = (100, 100_000_000)  # Rupiah per satuan
STOCK_RANGE = (0, 1_000_000)
LOW_STOCK_THRESHOLD = 10  # di bawah angka ini dianggap "stok menipis"

# ---------------------------------------------------------------------------
# 4. Foto produk
# ---------------------------------------------------------------------------
ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]
MAX_IMAGE_SIZE_MB = 2
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024
IMAGE_MAX_SIDE = 1000  # foto diperkecil agar sisi terpanjang maksimal 1000 px
THUMBNAIL_SIZE = (600, 450)  # rasio 4:3 untuk kartu produk

# ---------------------------------------------------------------------------
# 5. Keamanan
# ---------------------------------------------------------------------------
PBKDF2_ITERATIONS = 600_000  # rekomendasi OWASP untuk PBKDF2-HMAC-SHA256
MAX_LOGIN_ATTEMPTS = 5
LOGIN_LOCK_SECONDS = 60

# ---------------------------------------------------------------------------
# 6. Tampilan
# ---------------------------------------------------------------------------
APP_NAME = "EggMarket"
PRODUCTS_PER_PAGE = 12
FEATURED_COUNT = 6

# Data contoh dimasukkan otomatis saat database masih kosong.
# Set EGGMARKET_SEED_DEMO=0 untuk mematikannya (misalnya di server sungguhan).
SEED_DEMO_DATA = os.getenv("EGGMARKET_SEED_DEMO", "1") != "0"
