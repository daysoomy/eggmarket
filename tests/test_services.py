"""Tes untuk services/: autentikasi, toko, dan produk."""

import sqlite3

import pytest

import config
from services import auth_service, product_service, seller_service
from tests.conftest import PASSWORD, make_image_bytes, make_product_form, make_seller_form
from utils.exceptions import NotFoundError, ValidationError


# ---------------------------------------------------------------- password
def test_password_is_hashed_not_stored_plain(seller):
    with sqlite3.connect(config.DB_PATH) as conn:
        stored = conn.execute("SELECT password_hash FROM users").fetchone()[0]
    assert PASSWORD not in stored
    assert stored.startswith("pbkdf2_sha256$")
    assert auth_service.verify_password(PASSWORD, stored)
    assert not auth_service.verify_password("salah123", stored)


def test_same_password_gives_different_hash():
    assert auth_service.hash_password("rahasia123") != auth_service.hash_password("rahasia123")


# ---------------------------------------------------------------- register & login
def test_register_creates_user_and_store(seller):
    assert seller["store_id"] is not None
    assert seller["store_name"] == "Toko Uji"


def test_register_rejects_duplicate_email_case_insensitive(seller):
    with pytest.raises(ValidationError):
        auth_service.register_seller(make_seller_form(email="PENJUAL@contoh.test"))


def test_failed_registration_saves_nothing():
    with pytest.raises(ValidationError):
        auth_service.register_seller(make_seller_form(whatsapp="123"))
    with sqlite3.connect(config.DB_PATH) as conn:
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_login_success_and_generic_error_message(seller):
    session = auth_service.authenticate(" Penjual@Contoh.test ", PASSWORD)
    assert session["store_id"] == seller["store_id"]
    for email, password in [("penjual@contoh.test", "salah123"), ("tidakada@contoh.test", PASSWORD)]:
        with pytest.raises(ValidationError) as info:
            auth_service.authenticate(email, password)
        assert str(info.value) == "Email atau password salah."


# ---------------------------------------------------------------- produk
def test_create_product_with_image(seller):
    product_id = product_service.create_product(
        seller["store_id"], make_product_form(), make_image_bytes(), "foto.jpg"
    )
    product = product_service.get_product_detail(product_id)
    assert product["store_name"] == "Toko Uji"
    assert (config.STORAGE_DIR / product["image_path"]).exists()


def test_invalid_product_does_not_leave_image(seller):
    with pytest.raises(ValidationError):
        product_service.create_product(seller["store_id"], make_product_form(price=0),
                                       make_image_bytes(), "foto.jpg")
    assert not any(config.UPLOAD_DIR.iterdir())


def test_seller_cannot_edit_or_delete_other_sellers_product(seller, other_seller):
    product_id = product_service.create_product(seller["store_id"], make_product_form())
    with pytest.raises(NotFoundError):
        product_service.update_product(product_id, other_seller["store_id"], make_product_form(stock=1))
    with pytest.raises(NotFoundError):
        product_service.delete_product(product_id, other_seller["store_id"])
    assert product_service.get_product_detail(product_id)["stock"] == 50


def test_update_replaces_and_deletes_old_image(seller):
    product_id = product_service.create_product(
        seller["store_id"], make_product_form(), make_image_bytes(), "lama.jpg"
    )
    old_path = config.STORAGE_DIR / product_service.get_product_detail(product_id)["image_path"]
    product_service.update_product(product_id, seller["store_id"], make_product_form(stock=10),
                                   make_image_bytes("PNG"), "baru.png")
    updated = product_service.get_product_detail(product_id)
    assert updated["stock"] == 10
    assert not old_path.exists()
    assert (config.STORAGE_DIR / updated["image_path"]).exists()


def test_delete_removes_product_and_image(seller):
    product_id = product_service.create_product(
        seller["store_id"], make_product_form(), make_image_bytes(), "foto.jpg"
    )
    image = config.STORAGE_DIR / product_service.get_product_detail(product_id)["image_path"]
    product_service.delete_product(product_id, seller["store_id"])
    assert product_service.get_product_detail(product_id) is None
    assert not image.exists()


def test_search_filter_sort_and_pagination(seller, other_seller):
    store_a, store_b = seller["store_id"], other_seller["store_id"]
    product_service.create_product(store_a, make_product_form(product_name="Telur Bebek A",
                                                              category="Telur Bebek", price=3000, unit="butir"))
    product_service.create_product(store_a, make_product_form(product_name="Telur Ras A", price=27000))
    product_service.create_product(store_b, make_product_form(product_name="Telur Bebek B",
                                                              category="Telur Bebek", price=3500,
                                                              unit="butir", stock=0))

    assert product_service.search_catalog(keyword="bebek")["total"] == 2
    assert product_service.search_catalog(city="Malang")["total"] == 1
    assert product_service.search_catalog(category="Telur Bebek", hide_empty=True)["total"] == 1
    cheapest = product_service.search_catalog(sort="Harga termurah")["items"][0]
    assert cheapest["product_name"] == "Telur Bebek A"

    page2 = product_service.search_catalog(per_page=2, page=2)
    assert page2["total_pages"] == 2 and len(page2["items"]) == 1
    # halaman di luar jangkauan dikoreksi otomatis
    assert product_service.search_catalog(per_page=2, page=99)["page"] == 2


def test_search_is_safe_from_sql_injection(seller):
    product_service.create_product(seller["store_id"], make_product_form())
    assert product_service.search_catalog(keyword="' OR 1=1 --")["total"] == 0
    assert product_service.search_catalog(keyword="%")["total"] == 0  # % dicari sebagai teks
    assert product_service.search_catalog(sort="price; DROP TABLE products")["total"] == 1


def test_featured_skips_out_of_stock(seller):
    product_service.create_product(seller["store_id"], make_product_form(product_name="Ada stok"))
    product_service.create_product(seller["store_id"], make_product_form(product_name="Habis", stock=0))
    names = [p["product_name"] for p in product_service.featured_products()]
    assert names == ["Ada stok"]


def test_summary_and_csv(seller):
    store_id = seller["store_id"]
    product_service.create_product(store_id, make_product_form(stock=0))
    product_service.create_product(store_id, make_product_form(product_name="Puyuh", stock=5,
                                                               category="Telur Puyuh"))
    products = product_service.list_store_products(store_id)
    summary = product_service.store_summary(products)
    assert summary == {"total": 2, "out_of_stock": 1, "low_stock": 1, "categories": 2}
    csv_text = product_service.products_csv(products).decode("utf-8-sig")
    assert csv_text.splitlines()[0].startswith("id;product_name")


# ---------------------------------------------------------------- toko
def test_update_store_profile(seller):
    updated = seller_service.update_store_profile(seller["store_id"], {
        "store_name": "Toko Baru", "whatsapp": "+62 811 2222 3333", "phone": "",
        "address": "Jl. Baru No. 2, Gubeng", "city": "sidoarjo", "description": "",
    })
    assert updated["store_name"] == "Toko Baru"
    assert updated["whatsapp"] == "6281122223333"
    assert seller_service.list_cities() == ["Sidoarjo"]
