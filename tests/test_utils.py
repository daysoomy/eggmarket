"""Tes untuk utils/: validasi, format, WhatsApp, dan foto."""

import pytest

import config
from tests.conftest import make_image_bytes, make_product_form, make_seller_form
from utils import image_utils, validators
from utils.exceptions import ValidationError
from utils.formatters import format_datetime, format_rupiah, format_stock, format_whatsapp_display
from utils.whatsapp import build_maps_link, build_product_whatsapp_link


# ---------------------------------------------------------------- validators
@pytest.mark.parametrize("raw, expected", [
    ("081234567890", "6281234567890"),
    ("0812-3456-7890", "6281234567890"),
    ("+62 812 3456 7890", "6281234567890"),
    ("6281234567890", "6281234567890"),
    ("81234567890", "6281234567890"),
    ("12345", None),
    ("0211234567", None),   # bukan nomor HP (tidak diawali 08)
    ("", None),
])
def test_normalize_whatsapp(raw, expected):
    assert validators.normalize_whatsapp(raw) == expected


def test_normalize_city():
    assert validators.normalize_city("  kota   MALANG ") == "Kota Malang"


def test_validate_product_ok():
    data = validators.validate_product(make_product_form(product_name="  Telur   Bebek  "))
    assert data["product_name"] == "Telur Bebek"
    assert data["price"] == 28000


def test_validate_product_collects_all_errors():
    form = make_product_form(product_name="ab", price=0, stock=-1, unit="lusin", category="Ikan")
    with pytest.raises(ValidationError) as info:
        validators.validate_product(form)
    assert len(info.value.messages) == 5


def test_validate_product_rejects_decimal_and_missing_price():
    with pytest.raises(ValidationError):
        validators.validate_product(make_product_form(price=2500.5))
    with pytest.raises(ValidationError):
        validators.validate_product(make_product_form(price=None))


@pytest.mark.parametrize("password, confirm", [
    ("pendek1", "pendek1"),           # kurang dari 8 karakter
    ("hanyahuruf", "hanyahuruf"),     # tidak ada angka
    ("rahasia123", "rahasia124"),     # konfirmasi beda
])
def test_registration_password_rules(password, confirm):
    with pytest.raises(ValidationError):
        validators.validate_registration(make_seller_form(password=password, confirm_password=confirm))


def test_registration_normalizes_data():
    user, store = validators.validate_registration(make_seller_form(email="  Budi@Mail.COM "))
    assert user["email"] == "budi@mail.com"
    assert store["whatsapp"] == "6281234567890"
    assert store["city"] == "Surabaya"


# ---------------------------------------------------------------- formatters
def test_formatters():
    assert format_rupiah(28000) == "Rp28.000"
    assert format_rupiah(1250000) == "Rp1.250.000"
    assert format_stock(0, "kg") == "Stok habis"
    assert format_stock(1500, "butir") == "1.500 butir"
    assert format_whatsapp_display("6281234567890") == "+62 812-3456-7890"
    assert format_datetime("2026-12-05 12:40:00") == "5 Des 2026, 19:40 WIB"


# ---------------------------------------------------------------- whatsapp
def test_whatsapp_link_contains_encoded_product_message():
    product = {"store_name": "Toko A", "product_name": "Telur Bebek", "price": 3200,
               "unit": "butir", "whatsapp": "6281234567890"}
    url = build_product_whatsapp_link(product)
    assert url.startswith("https://wa.me/6281234567890?text=")
    assert "Telur%20Bebek" in url
    assert "Rp3.200%2Fbutir" in url
    assert " " not in url


def test_maps_link():
    url = build_maps_link("Jl. Keputih No. 8", "Surabaya")
    assert url.startswith("https://www.google.com/maps/search/?api=1&query=")
    assert "Surabaya" in url


# ---------------------------------------------------------------- image_utils
def test_save_image_resizes_and_converts_to_jpeg():
    path = image_utils.save_product_image(make_image_bytes("PNG", (2400, 1800)), "foto.png")
    full = config.STORAGE_DIR / path
    assert path.startswith("uploads/products/") and path.endswith(".jpg")
    assert full.exists()
    from PIL import Image
    with Image.open(full) as img:
        assert max(img.size) == config.IMAGE_MAX_SIDE


def test_save_image_handles_transparent_png():
    path = image_utils.save_product_image(make_image_bytes("PNG", mode="RGBA"), "transparan.png")
    assert (config.STORAGE_DIR / path).exists()


@pytest.mark.parametrize("data, name", [
    (b"bukan gambar sama sekali", "palsu.jpg"),   # isi bukan gambar
    (make_image_bytes(), "skrip.py"),             # ekstensi dilarang
    (b"", "kosong.jpg"),                          # file kosong
])
def test_save_image_rejects_invalid_files(data, name):
    with pytest.raises(ValidationError):
        image_utils.save_product_image(data, name)


def test_save_image_rejects_too_large(monkeypatch):
    monkeypatch.setattr(config, "MAX_IMAGE_SIZE_BYTES", 100)
    with pytest.raises(ValidationError):
        image_utils.save_product_image(make_image_bytes(), "besar.jpg")


def test_resolve_image_path_blocks_path_traversal():
    assert image_utils.resolve_image_path("../../config.py") == config.PLACEHOLDER_IMAGE
    assert image_utils.resolve_image_path(None) == config.PLACEHOLDER_IMAGE
