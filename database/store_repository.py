"""
database/store_repository.py - Semua perintah SQL untuk tabel `stores`.
"""

from database.db import row_to_dict


def create_store(conn, user_id: int, data: dict) -> int:
    """Simpan toko baru. `data` sudah divalidasi oleh service."""
    cursor = conn.execute(
        """
        INSERT INTO stores (user_id, store_name, phone, whatsapp, address, city, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            data["store_name"],
            data.get("phone"),
            data["whatsapp"],
            data["address"],
            data["city"],
            data.get("description"),
        ),
    )
    return cursor.lastrowid


def get_store_by_user_id(conn, user_id: int):
    row = conn.execute("SELECT * FROM stores WHERE user_id = ?", (user_id,)).fetchone()
    return row_to_dict(row)


def get_store_by_id(conn, store_id: int):
    row = conn.execute("SELECT * FROM stores WHERE id = ?", (store_id,)).fetchone()
    return row_to_dict(row)


def update_store(conn, store_id: int, data: dict) -> int:
    """Perbarui profil toko. Mengembalikan jumlah baris yang berubah."""
    cursor = conn.execute(
        """
        UPDATE stores
           SET store_name = ?, phone = ?, whatsapp = ?, address = ?,
               city = ?, description = ?, updated_at = CURRENT_TIMESTAMP
         WHERE id = ?
        """,
        (
            data["store_name"],
            data.get("phone"),
            data["whatsapp"],
            data["address"],
            data["city"],
            data.get("description"),
            store_id,
        ),
    )
    return cursor.rowcount


def list_cities(conn) -> list:
    """Daftar kota yang benar-benar punya toko, untuk pilihan filter."""
    rows = conn.execute("SELECT DISTINCT city FROM stores ORDER BY city").fetchall()
    return [row["city"] for row in rows]
