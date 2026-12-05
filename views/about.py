"""
views/about.py - Halaman Tentang Kami.
"""

import streamlit as st

from components import auth_state, routes

st.title("Tentang EggMarket")
st.markdown(
    "EggMarket adalah katalog digital khusus telur. Tujuannya sederhana: membantu "
    "**peternak, supplier, distributor, dan pedagang telur** ditemukan oleh lebih banyak "
    "pembeli, tanpa harus membangun toko online sendiri."
)

st.subheader("Tujuan marketplace")
st.markdown(
    "- Memperluas jangkauan pemasaran pelaku usaha telur, terutama usaha kecil.\n"
    "- Memudahkan pembeli membandingkan harga dan menemukan penjual terdekat.\n"
    "- Menjaga transaksi tetap sederhana: pembeli dan penjual bertemu langsung di WhatsApp."
)

seller_col, buyer_col = st.columns(2, gap="large")
with seller_col:
    with st.container(border=True):
        st.subheader("Manfaat bagi penjual")
        st.markdown(
            "- Daftar gratis, tanpa potongan transaksi.\n"
            "- Produk tampil di katalog yang bisa dicari berdasarkan jenis dan kota.\n"
            "- Pembeli menghubungi langsung lewat WhatsApp dengan pesan yang sudah terisi.\n"
            "- Kelola harga, stok, dan foto produk sendiri kapan saja."
        )
with buyer_col:
    with st.container(border=True):
        st.subheader("Manfaat bagi pembeli")
        st.markdown(
            "- Tidak perlu membuat akun.\n"
            "- Bandingkan harga per butir, kg, rak, tray, atau peti.\n"
            "- Lihat alamat penjual dan buka lokasinya di Google Maps.\n"
            "- Tanya stok dan negosiasi langsung dengan penjual."
        )

st.subheader("Cara kerja")
step1, step2, step3 = st.columns(3)
step1.markdown("**1. Cari**  \nTemukan telur di Marketplace dengan pencarian dan filter.")
step2.markdown("**2. Bandingkan**  \nBuka detail produk untuk melihat stok, harga, dan lokasi.")
step3.markdown("**3. Hubungi**  \nKlik Hubungi Penjual dan lanjutkan transaksi di WhatsApp.")

st.info(
    "EggMarket tidak memproses pembayaran. Seluruh negosiasi dan transaksi dilakukan "
    "langsung antara pembeli dan penjual. Pastikan kamu mengenal penjual sebelum mentransfer uang.",
    icon=":material/shield:",
)

if not auth_state.is_logged_in():
    if st.button("Daftar sebagai Penjual", type="primary", icon=":material/storefront:"):
        st.switch_page(routes.REGISTER)
