"""
views/home.py - Landing page (Beranda).

Isi: hero dengan headline, tombol Jelajahi Produk, angka singkat,
tiga manfaat utama, produk unggulan, dan ajakan menjadi penjual.
"""

import streamlit as st

import config
from components import auth_state, flash, routes
from components.product_card import render_product_grid
from services import product_service, seller_service

flash.show_flash()

# ---------------------------------------------------------------------------
# 1. Hero
# ---------------------------------------------------------------------------
catalog = product_service.search_catalog(per_page=1)
cities = seller_service.list_cities()

with st.container(key="em-hero"):
    left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with left:
        st.html(
            f"""
            <span class="em-eyebrow">Marketplace khusus telur</span>
            <h1 class="em-hero-title">Telur segar langsung dari peternak di sekitarmu</h1>
            <p class="em-hero-text">Bandingkan harga, temukan lokasi penjual, lalu chat
            langsung lewat WhatsApp. Tanpa perantara, tanpa biaya.</p>
            <div class="em-stats">
              <div class="em-stat"><strong>{catalog["total"]}</strong><span>produk telur</span></div>
              <div class="em-stat"><strong>{len(cities)}</strong><span>kota penjual</span></div>
              <div class="em-stat"><strong>0%</strong><span>potongan transaksi</span></div>
            </div>
            """
        )
        b1, b2 = st.columns(2)
        if b1.button("Jelajahi Produk", type="primary", icon=":material/search:", width="stretch"):
            st.switch_page(routes.MARKETPLACE)
        if auth_state.is_logged_in():
            if b2.button("Buka Dashboard", icon=":material/dashboard:", width="stretch"):
                st.switch_page(routes.DASHBOARD)
        elif b2.button("Jual Telur di Sini", icon=":material/storefront:", width="stretch"):
            st.switch_page(routes.REGISTER)
    with right:
        st.image(str(config.ASSETS_DIR / "images" / "hero.png"), width="stretch")

st.space("medium")

# ---------------------------------------------------------------------------
# 2. Manfaat
# ---------------------------------------------------------------------------
st.html('<div class="em-section-title">Kenapa EggMarket?</div>')
benefits = [
    ("🔍", "Mudah dibandingkan", "Lihat harga per butir, kg, rak, tray, atau peti dari banyak penjual sekaligus."),
    ("📍", "Penjual terdekat", "Saring berdasarkan kota dan lihat alamat penjual lengkap dengan peta."),
    ("💬", "Langsung ke penjual", "Satu klik membuka WhatsApp dengan pesan yang sudah terisi nama produk."),
]
for column, (icon, title, text) in zip(st.columns(3, gap="medium"), benefits):
    with column:
        st.html(
            f"""<div class="em-benefit"><div class="em-benefit-icon">{icon}</div>
            <h4>{title}</h4><p>{text}</p></div>"""
        )

st.space("medium")

# ---------------------------------------------------------------------------
# 3. Produk unggulan
# ---------------------------------------------------------------------------
st.html(
    '<div class="em-section-title">Produk unggulan</div>'
    '<div class="em-section-sub">Produk terbaru yang stoknya masih tersedia.</div>'
)
featured = product_service.featured_products()
if featured:
    render_product_grid(featured, key_prefix="home")
    if st.button("Lihat semua produk", icon=":material/arrow_forward:", icon_position="right"):
        st.switch_page(routes.MARKETPLACE)
else:
    st.info("Belum ada produk. Jadilah penjual pertama di EggMarket!", icon=":material/egg:")

st.space("medium")

# ---------------------------------------------------------------------------
# 4. Ajakan menjadi penjual
# ---------------------------------------------------------------------------
with st.container(key="em-cta"):
    text_col, button_col = st.columns([2.2, 1], vertical_alignment="center")
    with text_col:
        st.html(
            """<p class="em-cta-title">Punya usaha telur?</p>
            <p class="em-cta-text">Daftarkan tokomu gratis. Produkmu langsung tampil di
            katalog dan pembeli bisa menghubungimu lewat WhatsApp.</p>"""
        )
    with button_col:
        if auth_state.is_logged_in():
            if st.button("Kelola Produk", type="primary", width="stretch"):
                st.switch_page(routes.DASHBOARD)
        elif st.button("Daftar sebagai Penjual", type="primary", width="stretch"):
            st.switch_page(routes.REGISTER)
