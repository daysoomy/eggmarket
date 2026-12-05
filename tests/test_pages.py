"""Tes halaman Streamlit dengan AppTest (tanpa membuka browser)."""

import pytest
from streamlit.testing.v1 import AppTest

from services import product_service
from tests.conftest import PASSWORD, make_product_form

APP = "../app.py"  # relatif terhadap file tes ini


def new_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=60).run()


@pytest.fixture
def product(seller):
    product_id = product_service.create_product(
        seller["store_id"], make_product_form(product_name="Telur <b>Tebal</b>")
    )
    return product_service.get_product_detail(product_id)


@pytest.mark.parametrize("page", [
    "views/home.py", "views/marketplace.py", "views/about.py", "views/login.py", "views/register.py",
])
def test_public_pages_render_without_error(page, product):
    app = new_app()
    app.switch_page(page).run()
    assert not app.exception


def test_detail_page_shows_product_and_escapes_html(product):
    app = new_app()
    app.switch_page("views/product_detail.py")
    app.query_params["id"] = str(product["id"])
    app.run()
    assert not app.exception
    page_html = " ".join(str(element.proto) for element in app.get("html"))
    assert "Telur &lt;b&gt;Tebal&lt;/b&gt;" in page_html  # tag HTML tidak dijalankan


def test_detail_page_with_unknown_id_shows_warning():
    app = new_app()
    app.switch_page("views/product_detail.py")
    app.query_params["id"] = "99999"
    app.run()
    assert app.warning and "tidak ditemukan" in app.warning[0].value


def test_dashboard_requires_login():
    app = new_app()
    app.switch_page("views/seller_dashboard.py").run()
    assert not any(title.value == "Dashboard Penjual" for title in app.title)


def test_login_then_dashboard(seller):
    app = new_app()
    app.switch_page("views/login.py").run()
    app.text_input[0].input(seller["email"])
    app.text_input[1].input(PASSWORD)
    app.button[0].click().run()
    assert not app.exception
    assert any(title.value == "Dashboard Penjual" for title in app.title)
    assert app.session_state["auth"]["store_id"] == seller["store_id"]
