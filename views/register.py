"""
views/register.py - Registrasi penjual: data akun + data toko dalam satu form.
"""

import streamlit as st

from components import auth_state, flash, routes
from services import auth_service
from utils.exceptions import ValidationError

if auth_state.is_logged_in():
    st.switch_page(routes.DASHBOARD)

_, center, _ = st.columns([1, 3, 1])
with center:
    st.html(
        '<p class="em-auth-title">Daftar sebagai penjual</p>'
        '<p class="em-auth-sub">Gratis. Setelah mendaftar, kamu langsung bisa menambahkan produk.</p>'
    )

    with st.form("register_form"):
        st.markdown("**1. Data akun**")
        name = st.text_input("Nama lengkap", max_chars=100)
        email = st.text_input("Email", placeholder="nama@email.com", autocomplete="email")
        col1, col2 = st.columns(2)
        password = col1.text_input("Password", type="password", autocomplete="new-password",
                                   help="Minimal 8 karakter, berisi huruf dan angka.")
        confirm = col2.text_input("Ulangi password", type="password", autocomplete="new-password")

        st.markdown("**2. Data toko**")
        store_name = st.text_input("Nama toko", max_chars=80, placeholder="Contoh: Peternakan Maju Jaya")
        col3, col4 = st.columns(2)
        whatsapp = col3.text_input("Nomor WhatsApp", placeholder="081234567890",
                                   help="Nomor ini dipakai tombol Hubungi Penjual.")
        phone = col4.text_input("Telepon lain (opsional)", placeholder="0341 123456")
        address = st.text_input("Alamat toko", max_chars=255,
                                placeholder="Nama jalan, nomor, kelurahan/kecamatan")
        city = st.text_input("Kota/Kabupaten", max_chars=60, placeholder="Contoh: Surabaya")
        description = st.text_area("Deskripsi toko (opsional)", max_chars=1000,
                                   placeholder="Ceritakan singkat tentang usahamu.")

        submitted = st.form_submit_button("Daftar sekarang", type="primary", width="stretch")

    if submitted:
        form = {
            "name": name, "email": email, "password": password, "confirm_password": confirm,
            "store_name": store_name, "whatsapp": whatsapp, "phone": phone,
            "address": address, "city": city, "description": description,
        }
        try:
            session_data = auth_service.register_seller(form)
        except ValidationError as error:
            flash.show_errors(error)
        else:
            auth_state.login(session_data)
            flash.set_flash(f"Pendaftaran berhasil. Selamat datang, {session_data['name']}! "
                            "Yuk tambahkan produk pertamamu di tab Tambah Produk.")
            st.switch_page(routes.DASHBOARD)

    st.page_link(routes.LOGIN, label="Sudah punya akun? Masuk", icon=":material/login:")
