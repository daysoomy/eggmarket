"""
views/marketplace.py - Katalog produk dengan pencarian, filter, urutan, dan halaman.

Filter memakai persist_state="session", jadi pilihan filter tetap tersimpan
saat pembeli membuka Detail Produk lalu kembali ke sini.
"""

import streamlit as st

import config
from components import flash
from components.product_card import render_product_grid
from services import product_service, seller_service

ALL_CATEGORIES = "Semua jenis"
ALL_CITIES = "Semua kota"
ALL_UNITS = "Semua satuan"

DEFAULT_FILTERS = {
    "mp_keyword": "",
    "mp_category": ALL_CATEGORIES,
    "mp_city": ALL_CITIES,
    "mp_unit": ALL_UNITS,
    "mp_sort": "Terbaru",
    "mp_hide_empty": False,
}


def go_to_first_page() -> None:
    """Dipanggil setiap kali filter berubah: kembali ke halaman 1."""
    st.session_state["mp_page"] = 1


def reset_filters() -> None:
    for key, value in DEFAULT_FILTERS.items():
        st.session_state[key] = value
    go_to_first_page()


def change_page(step: int) -> None:
    st.session_state["mp_page"] = st.session_state.get("mp_page", 1) + step


flash.show_flash()
st.title("Marketplace Telur")
st.caption("Cari telur berdasarkan nama, jenis, kota, dan satuan. Klik Hubungi Penjual untuk chat via WhatsApp.")

category_options = [ALL_CATEGORIES] + config.CATEGORIES
city_options = [ALL_CITIES] + seller_service.list_cities()
unit_options = [ALL_UNITS] + config.UNITS
sort_options = list(config.SORT_OPTIONS.keys())

# Jika kota yang tersimpan sudah tidak ada (misalnya toko pindah kota), kembalikan ke default.
if st.session_state.get("mp_city", ALL_CITIES) not in city_options:
    st.session_state["mp_city"] = ALL_CITIES

# ---------------------------------------------------------------------------
# Kotak filter
# ---------------------------------------------------------------------------
with st.container(border=True):
    keyword = st.text_input(
        "Cari produk",
        key="mp_keyword",
        placeholder="Contoh: telur bebek, puyuh, kampung",
        icon=":material/search:",
        max_chars=100,
        on_change=go_to_first_page,
        persist_state="session",
    )
    col1, col2, col3, col4 = st.columns(4)
    category = col1.selectbox("Jenis telur", category_options, key="mp_category",
                              on_change=go_to_first_page, persist_state="session")
    city = col2.selectbox("Kota penjual", city_options, key="mp_city",
                          on_change=go_to_first_page, persist_state="session")
    unit = col3.selectbox("Satuan", unit_options, key="mp_unit",
                          on_change=go_to_first_page, persist_state="session")
    sort = col4.selectbox("Urutkan", sort_options, key="mp_sort",
                          on_change=go_to_first_page, persist_state="session")
    left, right = st.columns([3, 1], vertical_alignment="center")
    hide_empty = left.toggle("Sembunyikan produk yang stoknya habis", key="mp_hide_empty",
                             on_change=go_to_first_page, persist_state="session")
    right.button("Reset filter", on_click=reset_filters, icon=":material/restart_alt:",
                 width="stretch")

# ---------------------------------------------------------------------------
# Hasil pencarian
# ---------------------------------------------------------------------------
result = product_service.search_catalog(
    keyword=keyword,
    category=None if category == ALL_CATEGORIES else category,
    city=None if city == ALL_CITIES else city,
    unit=None if unit == ALL_UNITS else unit,
    hide_empty=hide_empty,
    sort=sort,
    page=st.session_state.get("mp_page", 1),
)
st.session_state["mp_page"] = result["page"]  # simpan halaman yang sudah dikoreksi

if result["total"] == 0:
    st.info("Produk tidak ditemukan. Coba kata kunci lain atau reset filter.", icon=":material/search_off:")
    st.stop()

first = (result["page"] - 1) * config.PRODUCTS_PER_PAGE + 1
last = first + len(result["items"]) - 1
st.caption(f"Menampilkan {first}-{last} dari {result['total']} produk")

if sort != "Terbaru" and unit == ALL_UNITS and sort.startswith("Harga"):
    st.caption("Tips: pilih satu satuan (misalnya kg) agar perbandingan harga lebih adil.")

render_product_grid(result["items"], key_prefix="mp")

# ---------------------------------------------------------------------------
# Tombol halaman
# ---------------------------------------------------------------------------
if result["total_pages"] > 1:
    st.space("small")
    prev_col, info_col, next_col = st.columns([1, 2, 1], vertical_alignment="center")
    prev_col.button("Sebelumnya", on_click=change_page, args=(-1,), disabled=result["page"] <= 1,
                    icon=":material/chevron_left:", width="stretch")
    info_col.html(
        f'<div style="text-align:center" class="em-muted">Halaman {result["page"]} dari {result["total_pages"]}</div>'
    )
    next_col.button("Berikutnya", on_click=change_page, args=(1,),
                    disabled=result["page"] >= result["total_pages"],
                    icon=":material/chevron_right:", icon_position="right", width="stretch")
