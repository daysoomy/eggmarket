"""
views/login.py - Halaman Masuk untuk penjual.

Setelah 5 kali salah, form dikunci 60 detik (lihat components/auth_state.py).
"""

import streamlit as st

from components import auth_state, flash, routes
from services import auth_service
from utils.exceptions import ValidationError

if auth_state.is_logged_in():
    st.switch_page(routes.DASHBOARD)

_, center, _ = st.columns([1, 1.4, 1])
with center:
    flash.show_flash()
    st.html(
        '<p class="em-auth-title">Masuk sebagai penjual</p>'
        '<p class="em-auth-sub">Kelola produk dan profil tokomu di Dashboard.</p>'
    )

    wait_seconds = auth_state.seconds_until_unlock()
    if wait_seconds:
        st.warning(f"Terlalu banyak percobaan gagal. Coba lagi dalam {wait_seconds} detik.",
                   icon=":material/lock_clock:")

    with st.form("login_form"):
        email = st.text_input("Email", placeholder="nama@email.com", autocomplete="email")
        password = st.text_input("Password", type="password", autocomplete="current-password")
        submitted = st.form_submit_button("Masuk", type="primary", width="stretch",
                                          disabled=bool(wait_seconds))

    if submitted and not wait_seconds:
        try:
            session_data = auth_service.authenticate(email, password)
        except ValidationError as error:
            auth_state.register_failed_attempt()
            flash.show_errors(error)
        else:
            auth_state.login(session_data)
            flash.set_flash(f"Selamat datang kembali, {session_data['name']}!")
            st.switch_page(routes.DASHBOARD)

    st.page_link(routes.REGISTER, label="Belum punya akun? Daftar sebagai penjual",
                 icon=":material/person_add:")
