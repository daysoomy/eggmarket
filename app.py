"""
app.py - Titik masuk aplikasi EggMarket.

Jalankan dengan:
    streamlit run app.py

Streamlit menjalankan file ini dari atas ke bawah SETIAP kali pengguna
berinteraksi (klik tombol, ketik, pindah halaman). Urutannya:
1. Atur judul tab browser dan tata letak.
2. Siapkan database (hanya sekali per server, berkat @st.cache_resource).
3. Muat CSS kustom.
4. Susun menu, lalu jalankan halaman yang dipilih pengguna.
5. Tampilkan footer.
"""

import streamlit as st

import config
from components import footer, navbar, styles
from database.db import init_db
from database.seed import seed_demo_data

st.set_page_config(
    page_title=f"{config.APP_NAME} - Marketplace Telur",
    page_icon="🥚",
    layout="wide",
)


@st.cache_resource(show_spinner="Menyiapkan database...")
def prepare_database() -> bool:
    """Buat tabel jika belum ada, lalu isi data contoh jika database kosong.
    @st.cache_resource membuat fungsi ini hanya berjalan SEKALI selama server hidup."""
    init_db()
    if config.SEED_DEMO_DATA:
        seed_demo_data()
    return True


prepare_database()
styles.load_css()

current_page = navbar.build_navigation()
current_page.run()

footer.render_footer()
