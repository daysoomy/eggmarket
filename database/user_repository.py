"""
database/user_repository.py - Semua perintah SQL untuk tabel `users`.

Aturan repository:
- Hanya berisi SQL, tidak ada aturan bisnis (validasi dsb. ada di services).
- Selalu memakai tanda `?` agar aman dari SQL injection.
- Menerima `conn` dari pemanggil, supaya beberapa perintah bisa
  digabung dalam satu transaksi.
"""

from database.db import row_to_dict


def create_user(conn, name: str, email: str, password_hash: str, role: str = "seller") -> int:
    """Simpan user baru dan kembalikan id-nya."""
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (name, email, password_hash, role),
    )
    return cursor.lastrowid


def get_user_by_email(conn, email: str):
    """Cari user berdasarkan email (huruf besar/kecil dianggap sama)."""
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    return row_to_dict(row)


def get_user_by_id(conn, user_id: int):
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return row_to_dict(row)


def email_exists(conn, email: str) -> bool:
    row = conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone()
    return row is not None


def count_users(conn) -> int:
    return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
