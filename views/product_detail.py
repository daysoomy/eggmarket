"""
views/product_detail.py - Halaman detail satu produk.

Alamatnya /produk?id=12. Angka setelah id= dibaca dari st.query_params,
lalu dipakai untuk mengambil produk dari database.
"""

import html

import streamlit as st

from components import routes
from components.product_card import stock_badge_html
from services import product_service
from utils import image_utils
from utils.formatters import format_datetime, format_rupiah, format_stock, format_whatsapp_display
from utils.whatsapp import build_maps_link, build_product_whatsapp_link

st.page_link(routes.MARKETPLACE, label="Kembali ke Marketplace", icon=":material/arrow_back:")

product = product_service.get_product_detail(st.query_params.get("id"))
if product is None:
    st.warning("Produk tidak ditemukan. Mungkin sudah dihapus oleh penjualnya.", icon=":material/search_off:")
    if st.button("Lihat produk lain", type="primary"):
        st.switch_page(routes.MARKETPLACE)
    st.stop()

image_col, info_col = st.columns([1, 1], gap="large")

with image_col:
    st.image(str(image_utils.resolve_image_path(product["image_path"])), width="stretch")

with info_col:
    st.html(
        f"""
        <div class="em-detail-category">{html.escape(product["category"])}</div>
        <div class="em-detail-title">{html.escape(product["product_name"])}</div>
        <div class="em-detail-price">{format_rupiah(product["price"])}
          <span>/ {html.escape(product["unit"])}</span></div>
        <div style="margin:0.4rem 0 0.8rem">{stock_badge_html(product["stock"], product["unit"])}</div>
        """
    )
    st.link_button("Hubungi Penjual via WhatsApp", build_product_whatsapp_link(product),
                   type="primary", icon=":material/chat:", width="stretch")
    st.caption("WhatsApp akan terbuka dengan pesan yang sudah menyebut nama dan harga produk ini.")

    st.subheader("Deskripsi")
    description = product["description"] or "Penjual belum menambahkan deskripsi."
    st.html(f'<div class="em-detail-desc">{html.escape(description)}</div>')
    st.caption(f"Stok tersedia: {format_stock(product['stock'], product['unit'])} · "
               f"Diperbarui {format_datetime(product['updated_at'])}")

st.space("medium")

# ---------------------------------------------------------------------------
# Informasi penjual
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader("Informasi penjual")
    left, right = st.columns([2, 1], gap="large")
    with left:
        phone_line = ""
        if product["phone"]:
            phone_line = f'<div class="em-info-row">☎️ Telepon: {html.escape(product["phone"])}</div>'
        store_description = ""
        if product["store_description"]:
            store_description = (
                f'<p class="em-muted" style="margin-top:0.5rem">'
                f'{html.escape(product["store_description"])}</p>'
            )
        st.html(
            f"""
            <div class="em-seller-name">{html.escape(product["store_name"])}</div>
            <div class="em-info-row">📍 {html.escape(product["address"])}, {html.escape(product["city"])}</div>
            <div class="em-info-row">💬 WhatsApp: {html.escape(format_whatsapp_display(product["whatsapp"]))}</div>
            {phone_line}
            {store_description}
            """
        )
    with right:
        st.link_button("Lihat di Google Maps", build_maps_link(product["address"], product["city"]),
                       icon=":material/map:", width="stretch")
        st.link_button("Chat penjual", build_product_whatsapp_link(product),
                       icon=":material/chat:", width="stretch")
