"""
components/navbar.py - Logo dan menu navigasi di bagian atas.

Menu berubah sesuai status login:
- belum login : Beranda, Marketplace, Tentang Kami, Masuk, Daftar Penjual
- sudah login : Beranda, Marketplace, Tentang Kami, Dashboard, Keluar

Semua halaman SELALU didaftarkan. Yang berubah hanya `visibility`
(tampil atau tidak di menu). Dengan begitu, link langsung ke halaman mana pun
tidak pernah error "page not found"; halaman itu sendiri yang mengecek akses.
"""

import streamlit as st

import config
from components import auth_state, flash, routes


def _logout_page() -> None:
    """'Halaman' Keluar: hapus sesi lalu kembali ke Beranda."""
    auth_state.logout()
    flash.set_flash("Anda sudah keluar. Sampai jumpa lagi!", "info")
    st.switch_page(routes.HOME)


def build_navigation():
    """Siapkan menu dan kembalikan halaman yang sedang dibuka."""
    logged_in = auth_state.is_logged_in()
    show_if_guest = "hidden" if logged_in else "visible"
    show_if_seller = "visible" if logged_in else "hidden"

    st.logo(str(config.LOGO_PATH), size="large")

    pages = [
        st.Page(routes.HOME, title="Beranda", icon=":material/home:", default=True),
        st.Page(routes.MARKETPLACE, title="Marketplace", icon=":material/storefront:",
                url_path="marketplace"),
        st.Page(routes.ABOUT, title="Tentang Kami", icon=":material/info:", url_path="tentang"),
        # Detail produk tidak tampil di menu, tapi bisa dibuka lewat /produk?id=...
        st.Page(routes.PRODUCT_DETAIL, title="Detail Produk", icon=":material/egg:",
                url_path="produk", visibility="hidden"),
        st.Page(routes.LOGIN, title="Masuk", icon=":material/login:", url_path="masuk",
                visibility=show_if_guest),
        st.Page(routes.REGISTER, title="Daftar Penjual", icon=":material/person_add:",
                url_path="daftar", visibility=show_if_guest),
        st.Page(routes.DASHBOARD, title="Dashboard", icon=":material/dashboard:",
                url_path="dashboard", visibility=show_if_seller),
        st.Page(_logout_page, title="Keluar", icon=":material/logout:", url_path="keluar",
                visibility=show_if_seller),
    ]
    return st.navigation(pages, position="top")
