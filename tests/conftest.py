"""
tests/conftest.py - Persiapan bersama untuk semua tes.

Tes memakai folder sementara, BUKAN database aslimu. Environment variable
di bawah ini harus diatur SEBELUM modul project di-import, karena
config.py membaca lokasi penyimpanan saat pertama kali di-import.
"""

import os
import shutil
import tempfile
from io import BytesIO

_TEST_STORAGE = tempfile.mkdtemp(prefix="eggmarket-test-")
os.environ["EGGMARKET_DATA_DIR"] = _TEST_STORAGE
os.environ["EGGMARKET_SEED_DEMO"] = "0"

import pytest  # noqa: E402
from PIL import Image  # noqa: E402

import config  # noqa: E402
from database.db import init_db  # noqa: E402
from services import auth_service  # noqa: E402

# Hash password dengan 600.000 iterasi memang sengaja lambat.
# Untuk tes, iterasi dikurangi supaya tes selesai cepat.
config.PBKDF2_ITERATIONS = 1_000
auth_service.hash_password.__defaults__ = (config.PBKDF2_ITERATIONS,)

PASSWORD = "rahasia123"


@pytest.fixture(autouse=True)
def fresh_storage():
    """Setiap tes mulai dengan database dan folder foto yang kosong."""
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    if config.UPLOAD_DIR.exists():
        shutil.rmtree(config.UPLOAD_DIR)
    init_db()
    yield


def make_seller_form(email="penjual@contoh.test", store_name="Toko Uji", city="surabaya", **extra):
    form = {
        "name": "Penjual Uji",
        "email": email,
        "password": PASSWORD,
        "confirm_password": PASSWORD,
        "store_name": store_name,
        "whatsapp": "0812-3456-7890",
        "phone": "",
        "address": "Jl. Teknik Kimia No. 1, Sukolilo",
        "city": city,
        "description": "",
    }
    form.update(extra)
    return form


def make_product_form(**extra):
    form = {
        "product_name": "Telur Ayam Ras Uji",
        "category": "Telur Ayam Ras",
        "unit": "kg",
        "price": 28000,
        "stock": 50,
        "description": "Telur segar",
    }
    form.update(extra)
    return form


def make_image_bytes(fmt="JPEG", size=(640, 480), mode="RGB"):
    buffer = BytesIO()
    Image.new(mode, size, (200, 150, 90) if mode == "RGB" else (200, 150, 90, 0)).save(buffer, fmt)
    return buffer.getvalue()


@pytest.fixture
def seller():
    """Satu penjual yang sudah terdaftar (data sesi)."""
    return auth_service.register_seller(make_seller_form())


@pytest.fixture
def other_seller():
    return auth_service.register_seller(
        make_seller_form(email="lain@contoh.test", store_name="Toko Lain", city="Malang")
    )
