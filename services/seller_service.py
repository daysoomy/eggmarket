"""
services/seller_service.py - Logika profil toko.
"""

from database import store_repository
from database.db import get_connection
from utils import validators
from utils.exceptions import NotFoundError


def get_store(store_id: int) -> dict:
    with get_connection() as conn:
        store = store_repository.get_store_by_id(conn, store_id)
    if store is None:
        raise NotFoundError("Toko tidak ditemukan.")
    return store


def update_store_profile(store_id: int, form: dict) -> dict:
    """Validasi lalu simpan perubahan profil toko. Mengembalikan data terbaru."""
    store_data = validators.validate_store(form)
    with get_connection() as conn:
        changed = store_repository.update_store(conn, store_id, store_data)
        if changed == 0:
            raise NotFoundError("Toko tidak ditemukan.")
        return store_repository.get_store_by_id(conn, store_id)


def list_cities() -> list:
    with get_connection() as conn:
        return store_repository.list_cities(conn)
