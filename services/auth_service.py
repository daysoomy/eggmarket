"""
services/auth_service.py - Registrasi, login, dan pengamanan password.

Password TIDAK PERNAH disimpan dalam bentuk asli. Yang disimpan adalah
"hash": hasil olahan satu arah yang tidak bisa dikembalikan ke password asli.
Saat login, password yang diketik di-hash ulang lalu dibandingkan.

Format hash yang disimpan:
    pbkdf2_sha256$600000$<salt hex>$<hash hex>
    (algoritma)  (iterasi) (garam acak) (hasil)
"""

import hashlib
import hmac
import secrets
import sqlite3

import config
from database import store_repository, user_repository
from database.db import get_connection
from utils import validators
from utils.exceptions import ValidationError

_ALGORITHM = "pbkdf2_sha256"
_LOGIN_FAILED_MESSAGE = "Email atau password salah."


# ---------------------------------------------------------------------------
# Hash password
# ---------------------------------------------------------------------------
def hash_password(password: str, iterations: int = config.PBKDF2_ITERATIONS) -> str:
    """Ubah password menjadi hash PBKDF2-HMAC-SHA256 dengan salt acak."""
    salt = secrets.token_bytes(16)  # 16 byte acak, berbeda untuk setiap user
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{_ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Cocokkan password dengan hash yang tersimpan."""
    try:
        algorithm, iterations, salt_hex, digest_hex = stored_hash.split("$")
        iterations = int(iterations)
        salt = bytes.fromhex(salt_hex)
    except (ValueError, AttributeError):
        return False
    if algorithm != _ALGORITHM:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    # compare_digest membandingkan dengan waktu yang selalu sama,
    # sehingga penyerang tidak bisa menebak dari lamanya proses.
    return hmac.compare_digest(digest.hex(), digest_hex)


_dummy_hash = None


def _get_dummy_hash() -> str:
    """Hash palsu untuk email yang tidak terdaftar, agar waktu prosesnya sama
    dengan email terdaftar. Penyerang jadi tidak bisa menebak email mana yang ada."""
    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = hash_password(secrets.token_hex(16))
    return _dummy_hash


# ---------------------------------------------------------------------------
# Data sesi login
# ---------------------------------------------------------------------------
def _build_session(user: dict, store: dict) -> dict:
    """Data kecil yang disimpan di st.session_state setelah login."""
    return {
        "user_id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "store_id": store["id"] if store else None,
        "store_name": store["store_name"] if store else None,
    }


def register_seller(form: dict) -> dict:
    """Daftarkan penjual baru beserta tokonya. Mengembalikan data sesi.

    User dan toko dibuat dalam SATU transaksi: jika pembuatan toko gagal,
    user yang sudah terlanjur dibuat ikut dibatalkan.
    """
    user_data, store_data = validators.validate_registration(form)
    password_hash = hash_password(user_data["password"])
    try:
        with get_connection() as conn:
            if user_repository.email_exists(conn, user_data["email"]):
                raise ValidationError("Email sudah terdaftar. Silakan masuk atau pakai email lain.")
            user_id = user_repository.create_user(
                conn, user_data["name"], user_data["email"], password_hash
            )
            store_repository.create_store(conn, user_id, store_data)
            user = user_repository.get_user_by_id(conn, user_id)
            store = store_repository.get_store_by_user_id(conn, user_id)
    except sqlite3.IntegrityError:
        # Bisa terjadi jika dua orang mendaftar dengan email sama di detik yang sama.
        raise ValidationError("Email sudah terdaftar. Silakan masuk atau pakai email lain.") from None
    return _build_session(user, store)


def authenticate(email: str, password: str) -> dict:
    """Periksa email dan password. Mengembalikan data sesi jika benar."""
    email = validators.normalize_email(email)
    if not email or not password:
        raise ValidationError("Email dan password wajib diisi.")

    with get_connection() as conn:
        user = user_repository.get_user_by_email(conn, email)
        store = store_repository.get_store_by_user_id(conn, user["id"]) if user else None

    if user is None:
        verify_password(password, _get_dummy_hash())  # samakan lama prosesnya
        raise ValidationError(_LOGIN_FAILED_MESSAGE)
    if not verify_password(password, user["password_hash"]):
        raise ValidationError(_LOGIN_FAILED_MESSAGE)
    return _build_session(user, store)
