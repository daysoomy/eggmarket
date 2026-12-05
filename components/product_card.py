"""
components/product_card.py - Kartu produk dan grid katalog.

Keamanan: semua teks dari database (nama produk, nama toko, kota) di-escape
dengan html.escape sebelum dimasukkan ke HTML. Jadi kalau ada yang menulis
nama produk berisi kode HTML, kode itu tampil sebagai teks biasa.
"""

import html
from pathlib import Path

import streamlit as st

import config
from components import routes
from utils import image_utils
from utils.formatters import format_rupiah, format_stock
from utils.whatsapp import build_product_whatsapp_link


@st.cache_data(show_spinner=False, max_entries=500)
def _thumbnail(path_text: str, modified_time: float) -> bytes:
    """Foto kecil rasio 4:3. Disimpan di cache supaya tidak dipotong ulang
    setiap kali halaman dimuat. `modified_time` ikut jadi kunci cache, jadi
    kalau fotonya diganti, cache otomatis diperbarui."""
    return image_utils.make_thumbnail_bytes(Path(path_text))


def product_thumbnail(product: dict) -> bytes:
    path = image_utils.resolve_image_path(product.get("image_path"))
    return _thumbnail(str(path), path.stat().st_mtime)


def stock_badge_html(stock: int, unit: str) -> str:
    if not stock:
        return '<span class="em-badge em-badge-empty">Stok habis</span>'
    if stock < config.LOW_STOCK_THRESHOLD:
        return f'<span class="em-badge em-badge-low">Sisa {html.escape(format_stock(stock, unit))}</span>'
    return f'<span class="em-badge em-badge-ok">Stok {html.escape(format_stock(stock, unit))}</span>'


def render_product_card(product: dict, key_prefix: str) -> None:
    """Satu kartu: foto, kategori, nama, harga, toko, stok, dan dua tombol."""
    product_id = product["id"]
    with st.container(border=True, key=f"em-card-{key_prefix}-{product_id}"):
        st.image(product_thumbnail(product), width="stretch")
        st.html(
            f"""
            <div class="em-card-body">
              <div class="em-card-category">{html.escape(product["category"])}</div>
              <div class="em-card-title">{html.escape(product["product_name"])}</div>
              <div class="em-card-price">{format_rupiah(product["price"])}
                <span>/ {html.escape(product["unit"])}</span></div>
              <div class="em-card-store">{html.escape(product["store_name"])}</div>
              <div class="em-card-city">{html.escape(product["city"])}</div>
              {stock_badge_html(product["stock"], product["unit"])}
            </div>
            """
        )
        if st.button("Lihat Detail", key=f"{key_prefix}-detail-{product_id}", width="stretch",
                     icon=":material/visibility:"):
            st.switch_page(routes.PRODUCT_DETAIL, query_params={"id": str(product_id)})
        st.link_button("Hubungi Penjual", build_product_whatsapp_link(product), type="primary",
                       width="stretch", icon=":material/chat:")


def render_product_grid(products: list, key_prefix: str, columns: int = 3) -> None:
    """Susun kartu dalam baris berisi `columns` kartu.
    Di layar HP, Streamlit otomatis menumpuk kolom menjadi satu."""
    for start in range(0, len(products), columns):
        row = st.columns(columns, gap="medium")
        for column, product in zip(row, products[start:start + columns]):
            with column:
                render_product_card(product, key_prefix)
