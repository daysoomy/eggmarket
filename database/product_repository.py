"""
database/product_repository.py - Semua perintah SQL untuk tabel `products`.

Perhatikan: query edit dan hapus SELALU memakai
    WHERE id = ? AND store_id = ?
Jadi penjual tidak mungkin mengubah produk milik toko lain, meskipun
ia mencoba mengirim id produk orang lain.
"""

import config
from database.db import row_to_dict, rows_to_dicts

# Kolom yang diambil saat menampilkan produk beserta info tokonya.
# Dipakai ulang di beberapa query supaya tidak menulis hal yang sama berkali-kali.
_PRODUCT_WITH_STORE = """
    SELECT p.*,
           s.store_name, s.city, s.address, s.whatsapp, s.phone,
           s.description AS store_description
      FROM products p
      JOIN stores s ON s.id = p.store_id
"""


def create_product(conn, store_id: int, data: dict) -> int:
    cursor = conn.execute(
        """
        INSERT INTO products
            (store_id, product_name, category, description, price, unit, stock, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            store_id,
            data["product_name"],
            data["category"],
            data.get("description"),
            data["price"],
            data["unit"],
            data["stock"],
            data.get("image_path"),
        ),
    )
    return cursor.lastrowid


def get_product_detail(conn, product_id: int):
    """Satu produk lengkap dengan info tokonya (untuk halaman detail)."""
    row = conn.execute(_PRODUCT_WITH_STORE + " WHERE p.id = ?", (product_id,)).fetchone()
    return row_to_dict(row)


def get_owned_product(conn, product_id: int, store_id: int):
    """Ambil produk HANYA jika produk itu milik toko `store_id`."""
    row = conn.execute(
        "SELECT * FROM products WHERE id = ? AND store_id = ?",
        (product_id, store_id),
    ).fetchone()
    return row_to_dict(row)


def update_product(conn, product_id: int, store_id: int, data: dict) -> int:
    """Perbarui produk milik toko. Mengembalikan jumlah baris yang berubah
    (0 berarti produk tidak ditemukan atau bukan milik toko ini)."""
    cursor = conn.execute(
        """
        UPDATE products
           SET product_name = ?, category = ?, description = ?, price = ?,
               unit = ?, stock = ?, image_path = ?, updated_at = CURRENT_TIMESTAMP
         WHERE id = ? AND store_id = ?
        """,
        (
            data["product_name"],
            data["category"],
            data.get("description"),
            data["price"],
            data["unit"],
            data["stock"],
            data.get("image_path"),
            product_id,
            store_id,
        ),
    )
    return cursor.rowcount


def delete_product(conn, product_id: int, store_id: int) -> int:
    cursor = conn.execute(
        "DELETE FROM products WHERE id = ? AND store_id = ?",
        (product_id, store_id),
    )
    return cursor.rowcount


def list_products_by_store(conn, store_id: int) -> list:
    rows = conn.execute(
        "SELECT * FROM products WHERE store_id = ? ORDER BY updated_at DESC, id DESC",
        (store_id,),
    ).fetchall()
    return rows_to_dicts(rows)


def latest_products(conn, limit: int) -> list:
    """Produk terbaru yang stoknya masih ada (untuk 'Produk unggulan')."""
    rows = conn.execute(
        _PRODUCT_WITH_STORE + " WHERE p.stock > 0 ORDER BY p.created_at DESC, p.id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return rows_to_dicts(rows)


def _escape_like(text: str) -> str:
    """Tanda % dan _ punya arti khusus di LIKE. Kita 'matikan' artinya
    supaya pencarian '50%' benar-benar mencari teks '50%'."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _build_filters(keyword=None, category=None, city=None, unit=None, hide_empty=False):
    """Susun bagian WHERE beserta parameternya berdasarkan filter yang dipilih."""
    conditions = []
    params = []
    if keyword:
        conditions.append("p.product_name LIKE ? ESCAPE '\\'")
        params.append(f"%{_escape_like(keyword)}%")
    if category:
        conditions.append("p.category = ?")
        params.append(category)
    if city:
        conditions.append("s.city = ?")
        params.append(city)
    if unit:
        conditions.append("p.unit = ?")
        params.append(unit)
    if hide_empty:
        conditions.append("p.stock > 0")
    where_sql = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    return where_sql, params


def search_products(conn, *, keyword=None, category=None, city=None, unit=None,
                    hide_empty=False, sort="Terbaru", limit=12, offset=0) -> list:
    """Cari produk untuk Marketplace.

    `sort` dicocokkan ke config.SORT_OPTIONS. Teks ORDER BY tidak pernah
    diambil langsung dari input pengguna, karena ORDER BY tidak bisa
    memakai tanda `?`.
    """
    where_sql, params = _build_filters(keyword, category, city, unit, hide_empty)
    order_sql = config.SORT_OPTIONS.get(sort, config.SORT_OPTIONS["Terbaru"])
    sql = f"{_PRODUCT_WITH_STORE}{where_sql} ORDER BY {order_sql} LIMIT ? OFFSET ?"
    rows = conn.execute(sql, params + [limit, offset]).fetchall()
    return rows_to_dicts(rows)


def count_products(conn, *, keyword=None, category=None, city=None, unit=None,
                   hide_empty=False) -> int:
    """Hitung jumlah produk yang cocok dengan filter (untuk paginasi)."""
    where_sql, params = _build_filters(keyword, category, city, unit, hide_empty)
    sql = "SELECT COUNT(*) FROM products p JOIN stores s ON s.id = p.store_id" + where_sql
    return conn.execute(sql, params).fetchone()[0]
