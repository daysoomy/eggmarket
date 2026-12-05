"""
services/product_service.py - Logika produk: katalog, detail, dan CRUD.

Aturan penting di file ini:
- Data dari form selalu divalidasi dulu (utils/validators.py).
- Setiap edit/hapus memakai store_id dari sesi login, sehingga penjual
  hanya bisa mengubah produk miliknya sendiri.
- Foto disimpan sebagai file; database hanya menyimpan lokasinya.
"""

import math

import pandas as pd

import config
from database import product_repository
from database.db import get_connection
from utils import image_utils, validators
from utils.exceptions import NotFoundError, ValidationError
from utils.formatters import format_rupiah, to_wib


def _parse_id(value):
    """Ubah id dari URL/form menjadi int positif. Kembalikan None jika tidak valid."""
    try:
        number = int(str(value))
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


# ---------------------------------------------------------------------------
# Untuk pembeli (tanpa login)
# ---------------------------------------------------------------------------
def get_product_detail(product_id):
    """Produk + info toko untuk halaman detail. None jika tidak ada."""
    product_id = _parse_id(product_id)
    if product_id is None:
        return None
    with get_connection() as conn:
        return product_repository.get_product_detail(conn, product_id)


def featured_products(limit: int = config.FEATURED_COUNT) -> list:
    with get_connection() as conn:
        return product_repository.latest_products(conn, limit)


def search_catalog(*, keyword="", category=None, city=None, unit=None, hide_empty=False,
                   sort="Terbaru", page=1, per_page=config.PRODUCTS_PER_PAGE) -> dict:
    """Cari produk untuk Marketplace, lengkap dengan info halaman (paginasi)."""
    filters = {
        "keyword": validators.clean_text(keyword)[:100] or None,
        "category": category if category in config.CATEGORIES else None,
        "city": city or None,
        "unit": unit if unit in config.UNITS else None,
        "hide_empty": bool(hide_empty),
    }
    if sort not in config.SORT_OPTIONS:
        sort = "Terbaru"

    with get_connection() as conn:
        total = product_repository.count_products(conn, **filters)
        total_pages = max(1, math.ceil(total / per_page))
        page = min(max(1, int(page)), total_pages)
        items = product_repository.search_products(
            conn, **filters, sort=sort, limit=per_page, offset=(page - 1) * per_page
        )
    return {"items": items, "total": total, "page": page, "total_pages": total_pages}


# ---------------------------------------------------------------------------
# Untuk penjual (wajib login)
# ---------------------------------------------------------------------------
def list_store_products(store_id: int) -> list:
    with get_connection() as conn:
        return product_repository.list_products_by_store(conn, store_id)


def get_owned_product(product_id, store_id: int) -> dict:
    product_id = _parse_id(product_id)
    with get_connection() as conn:
        product = product_repository.get_owned_product(conn, product_id or 0, store_id)
    if product is None:
        raise NotFoundError("Produk tidak ditemukan atau bukan milik toko Anda.")
    return product


def create_product(store_id: int, form: dict, image_bytes: bytes = None,
                   image_name: str = None) -> int:
    """Tambah produk baru. Mengembalikan id produk."""
    data = validators.validate_product(form)  # 1. validasi dulu
    data["image_path"] = None
    if image_bytes:
        data["image_path"] = image_utils.save_product_image(image_bytes, image_name)  # 2. simpan foto

    try:
        with get_connection() as conn:  # 3. simpan ke database
            return product_repository.create_product(conn, store_id, data)
    except Exception:
        # Jika database gagal, foto yang terlanjur disimpan dihapus lagi.
        image_utils.delete_product_image(data["image_path"])
        raise


def update_product(product_id, store_id: int, form: dict, image_bytes: bytes = None,
                   image_name: str = None, remove_image: bool = False) -> None:
    """Perbarui produk milik toko. Bisa sekaligus mengganti/menghapus foto."""
    current = get_owned_product(product_id, store_id)  # memastikan kepemilikan
    data = validators.validate_product(form)

    old_image = current["image_path"]
    new_image = None
    if image_bytes:
        new_image = image_utils.save_product_image(image_bytes, image_name)
        data["image_path"] = new_image
    elif remove_image:
        data["image_path"] = None
    else:
        data["image_path"] = old_image

    try:
        with get_connection() as conn:
            changed = product_repository.update_product(conn, current["id"], store_id, data)
            if changed == 0:
                raise NotFoundError("Produk tidak ditemukan atau bukan milik toko Anda.")
    except Exception:
        image_utils.delete_product_image(new_image)
        raise

    # Foto lama baru dihapus SETELAH database berhasil diperbarui.
    if old_image and data["image_path"] != old_image:
        image_utils.delete_product_image(old_image)


def delete_product(product_id, store_id: int) -> None:
    current = get_owned_product(product_id, store_id)
    with get_connection() as conn:
        changed = product_repository.delete_product(conn, current["id"], store_id)
    if changed == 0:
        raise NotFoundError("Produk tidak ditemukan atau bukan milik toko Anda.")
    image_utils.delete_product_image(current["image_path"])


# ---------------------------------------------------------------------------
# Ringkasan untuk Dashboard (memakai Pandas)
# ---------------------------------------------------------------------------
def products_dataframe(products: list) -> pd.DataFrame:
    """Ubah daftar produk menjadi tabel Pandas dengan nama kolom yang ramah."""
    columns = ["Nama produk", "Kategori", "Harga", "Satuan", "Stok", "Diperbarui"]
    if not products:
        return pd.DataFrame(columns=columns)
    df = pd.DataFrame(products)
    table = pd.DataFrame({
        "Nama produk": df["product_name"],
        "Kategori": df["category"],
        "Harga": df["price"].map(format_rupiah),
        "Satuan": df["unit"],
        "Stok": df["stock"].astype(int),
        "Diperbarui": df["updated_at"].map(
            lambda text: to_wib(text).strftime("%d-%m-%Y %H:%M") if to_wib(text) else "-"
        ),
    })
    return table[columns]


def store_summary(products: list) -> dict:
    """Angka ringkasan toko, dihitung dengan Pandas."""
    if not products:
        return {"total": 0, "out_of_stock": 0, "low_stock": 0, "categories": 0}
    df = pd.DataFrame(products)
    stock = df["stock"].astype(int)
    return {
        "total": int(len(df)),
        "out_of_stock": int((stock == 0).sum()),
        "low_stock": int(((stock > 0) & (stock < config.LOW_STOCK_THRESHOLD)).sum()),
        "categories": int(df["category"].nunique()),
    }


def products_csv(products: list) -> bytes:
    """Data produk dalam format CSV untuk tombol unduh.
    Pakai titik koma agar langsung terbaca rapi di Excel versi Indonesia."""
    if not products:
        raise ValidationError("Belum ada produk untuk diunduh.")
    df = pd.DataFrame(products)[
        ["id", "product_name", "category", "price", "unit", "stock", "description", "updated_at"]
    ]
    return df.to_csv(index=False, sep=";").encode("utf-8-sig")
