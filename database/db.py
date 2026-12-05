"""
database/db.py - Pintu masuk ke database SQLite.

Isi file ini:
- get_connection(): membuka koneksi yang aman dipakai dengan `with`.
- init_db(): membuat folder dan tabel jika belum ada.
- row_to_dict(): mengubah baris hasil query menjadi dict biasa.
"""

import sqlite3
from contextlib import contextmanager

import config


@contextmanager
def get_connection():
    """Buka koneksi ke database, lalu tutup lagi secara otomatis.

    Cara pakai:
        with get_connection() as conn:
            conn.execute("SELECT ...")

    Satu blok `with` = satu transaksi:
    - kalau semua perintah berhasil, perubahan disimpan (commit);
    - kalau ada error, SEMUA perubahan di blok itu dibatalkan (rollback).
    """
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    # row_factory membuat hasil query bisa diakses dengan nama kolom,
    # misalnya row["product_name"], bukan row[2].
    conn.row_factory = sqlite3.Row
    # PENTING: SQLite mematikan pengecekan foreign key secara bawaan.
    # Perintah ini harus dijalankan setiap kali koneksi dibuka.
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Siapkan folder data dan uploads, lalu buat tabel dari schema.sql.

    Aman dipanggil berkali-kali karena schema.sql memakai IF NOT EXISTS.
    """
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    schema_sql = config.SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema_sql)


def row_to_dict(row):
    """Ubah sqlite3.Row menjadi dict. Kembalikan None jika baris kosong."""
    return dict(row) if row is not None else None


def rows_to_dicts(rows) -> list:
    """Ubah daftar sqlite3.Row menjadi daftar dict."""
    return [dict(row) for row in rows]
