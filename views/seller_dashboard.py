"""
views/seller_dashboard.py - Dashboard penjual (wajib login).

Empat tab:
1. Ringkasan     : angka penting + tabel produk (Pandas) + unduh CSV
2. Produk Saya   : daftar produk dengan tombol Lihat, Edit, Hapus
3. Tambah Produk : form produk baru + unggah foto
4. Profil Toko   : ubah data toko

store_id SELALU diambil dari sesi login, bukan dari form. Inilah yang
memastikan penjual hanya bisa mengubah produk dan toko miliknya sendiri.
"""

import html

import streamlit as st

import config
from components import auth_state, flash, routes
from components.product_card import product_thumbnail, stock_badge_html
from services import product_service, seller_service
from utils.exceptions import NotFoundError, ValidationError
from utils.formatters import format_datetime, format_rupiah, format_whatsapp_display

# ---------------------------------------------------------------------------
# 0. Cek login (WAJIB di baris paling awal)
# ---------------------------------------------------------------------------
user = auth_state.require_login()
store_id = user["store_id"]

try:
    store = seller_service.get_store(store_id)
except NotFoundError:
    auth_state.logout()
    flash.set_flash("Data toko tidak ditemukan. Silakan masuk kembali.", "warning")
    st.switch_page(routes.LOGIN)


# ---------------------------------------------------------------------------
# Fungsi bantu: field form produk (dipakai di Tambah dan Edit)
# ---------------------------------------------------------------------------
def product_form_fields(defaults: dict, key_prefix: str) -> dict:
    """Tampilkan field produk dan kembalikan nilainya dalam bentuk dict."""
    name = st.text_input("Nama produk", value=defaults.get("product_name", ""), max_chars=100,
                         placeholder="Contoh: Telur Ayam Ras Grade A", key=f"{key_prefix}_name")
    col1, col2 = st.columns(2)
    category = col1.selectbox(
        "Jenis telur", config.CATEGORIES, key=f"{key_prefix}_category",
        index=config.CATEGORIES.index(defaults["category"]) if defaults.get("category") in config.CATEGORIES else 0,
    )
    unit = col2.selectbox(
        "Satuan", config.UNITS, key=f"{key_prefix}_unit",
        index=config.UNITS.index(defaults["unit"]) if defaults.get("unit") in config.UNITS else 1,
    )
    col3, col4 = st.columns(2)
    price = col3.number_input("Harga per satuan (Rp)", min_value=0, max_value=config.PRICE_RANGE[1],
                              value=defaults.get("price"), step=500, placeholder="Contoh: 28000",
                              key=f"{key_prefix}_price")
    stock = col4.number_input("Stok", min_value=0, max_value=config.STOCK_RANGE[1],
                              value=defaults.get("stock"), step=1, placeholder="Contoh: 50",
                              key=f"{key_prefix}_stock")
    description = st.text_area("Deskripsi (opsional)", value=defaults.get("description") or "",
                               max_chars=config.DESCRIPTION_MAX, key=f"{key_prefix}_desc",
                               placeholder="Ukuran, kesegaran, isi per rak/peti, area pengiriman, dll.")
    return {"product_name": name, "category": category, "unit": unit,
            "price": price, "stock": stock, "description": description}


def photo_uploader(label: str, key: str):
    return st.file_uploader(
        label, type=config.ALLOWED_IMAGE_EXTENSIONS, key=key,
        max_upload_size=config.MAX_IMAGE_SIZE_MB,
        help=f"JPG, PNG, atau WEBP. Maksimal {config.MAX_IMAGE_SIZE_MB} MB.",
    )


# ---------------------------------------------------------------------------
# Dialog Edit dan Hapus
# ---------------------------------------------------------------------------
@st.dialog("Edit produk", width="large")
def edit_product_dialog(product: dict) -> None:
    key_prefix = f"edit_{product['id']}"
    with st.form(f"{key_prefix}_form", border=False):
        values = product_form_fields(product, key_prefix)
        photo_col, option_col = st.columns([1, 2], vertical_alignment="center")
        photo_col.image(product_thumbnail(product), caption="Foto saat ini", width="stretch")
        with option_col:
            new_photo = photo_uploader("Ganti foto (opsional)", key=f"{key_prefix}_photo")
            remove_photo = False
            if product["image_path"]:
                remove_photo = st.checkbox("Hapus foto saat ini", key=f"{key_prefix}_remove")
        submitted = st.form_submit_button("Simpan perubahan", type="primary", width="stretch")

    if submitted:
        try:
            product_service.update_product(
                product["id"], store_id, values,
                image_bytes=new_photo.getvalue() if new_photo else None,
                image_name=new_photo.name if new_photo else None,
                remove_image=remove_photo,
            )
        except ValidationError as error:
            flash.show_errors(error)
        except NotFoundError as error:
            st.error(str(error))
        except Exception as error:  # noqa: BLE001 - error tak terduga tetap ditangani
            flash.show_unexpected_error(error)
        else:
            flash.set_flash(f"Produk {values['product_name'].strip()} berhasil diperbarui.")
            st.rerun()  # menutup dialog dan memuat ulang daftar produk


@st.dialog("Hapus produk?")
def delete_product_dialog(product: dict) -> None:
    st.html(
        f"<p>Produk <strong>{html.escape(product['product_name'])}</strong> akan dihapus "
        "permanen beserta fotonya. Tindakan ini tidak bisa dibatalkan.</p>"
    )
    cancel_col, confirm_col = st.columns(2)
    if cancel_col.button("Batal", width="stretch", key=f"cancel_del_{product['id']}"):
        st.rerun()
    if confirm_col.button("Ya, hapus", type="primary", width="stretch", key=f"confirm_del_{product['id']}"):
        try:
            product_service.delete_product(product["id"], store_id)
        except NotFoundError as error:
            st.error(str(error))
        except Exception as error:  # noqa: BLE001
            flash.show_unexpected_error(error)
        else:
            flash.set_flash(f"Produk {product['product_name']} sudah dihapus.", "info")
            st.rerun()


# ---------------------------------------------------------------------------
# 1. Header
# ---------------------------------------------------------------------------
products = product_service.list_store_products(store_id)

st.title("Dashboard Penjual")
st.caption(f"Halo, {user['name']} · Toko: {store['store_name']} ({store['city']})")
flash.show_flash()

tab_summary, tab_products, tab_add, tab_profile = st.tabs(
    ["Ringkasan", "Produk Saya", "Tambah Produk", "Profil Toko"], key="dashboard_tabs"
)

# ---------------------------------------------------------------------------
# 2. Tab Ringkasan
# ---------------------------------------------------------------------------
with tab_summary:
    summary = product_service.store_summary(products)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Jumlah produk", summary["total"], border=True)
    m2.metric("Stok habis", summary["out_of_stock"], border=True)
    m3.metric(f"Stok menipis (< {config.LOW_STOCK_THRESHOLD})", summary["low_stock"], border=True)
    m4.metric("Jenis telur", summary["categories"], border=True)

    if products:
        st.dataframe(product_service.products_dataframe(products), hide_index=True, width="stretch")
        st.download_button(
            "Unduh daftar produk (CSV)",
            data=product_service.products_csv(products),
            file_name="produk-eggmarket.csv",
            mime="text/csv",
            icon=":material/download:",
            on_click="ignore",
        )
    else:
        st.info("Belum ada produk. Buka tab **Tambah Produk** untuk mulai berjualan.",
                icon=":material/egg:")

# ---------------------------------------------------------------------------
# 3. Tab Produk Saya
# ---------------------------------------------------------------------------
with tab_products:
    if not products:
        st.info("Belum ada produk.", icon=":material/inventory_2:")
    else:
        search = st.text_input("Cari di produk saya", placeholder="Ketik nama produk",
                               icon=":material/search:", key="my_products_search")
        shown = [p for p in products if search.strip().lower() in p["product_name"].lower()]
        st.caption(f"{len(shown)} dari {len(products)} produk")

        for product in shown:
            with st.container(border=True, key=f"em-row-{product['id']}"):
                img_col, info_col, action_col = st.columns([1, 3, 1.2], vertical_alignment="center")
                img_col.image(product_thumbnail(product), width="stretch")
                info_col.html(
                    f"""
                    <div class="em-row-title">{html.escape(product["product_name"])}</div>
                    <div class="em-row-meta">{html.escape(product["category"])} ·
                      <strong>{format_rupiah(product["price"])}</strong> / {html.escape(product["unit"])}</div>
                    <div style="margin:0.3rem 0">{stock_badge_html(product["stock"], product["unit"])}</div>
                    <div class="em-row-meta">Diperbarui {format_datetime(product["updated_at"])}</div>
                    """
                )
                with action_col:
                    if st.button("Lihat", key=f"view_{product['id']}", icon=":material/visibility:",
                                 width="stretch"):
                        st.switch_page(routes.PRODUCT_DETAIL, query_params={"id": str(product["id"])})
                    if st.button("Edit", key=f"edit_btn_{product['id']}", icon=":material/edit:",
                                 width="stretch"):
                        edit_product_dialog(product)
                    if st.button("Hapus", key=f"delete_btn_{product['id']}", icon=":material/delete:",
                                 width="stretch"):
                        delete_product_dialog(product)

# ---------------------------------------------------------------------------
# 4. Tab Tambah Produk
# ---------------------------------------------------------------------------
with tab_add:
    # Nomor versi form: dinaikkan setelah berhasil menyimpan, sehingga
    # Streamlit membuat form baru yang kosong.
    version = st.session_state.setdefault("add_form_version", 0)
    with st.form(f"add_product_form_{version}"):
        st.markdown("**Data produk**")
        values = product_form_fields({}, key_prefix=f"add_{version}")
        photo = photo_uploader("Foto produk (opsional, sangat disarankan)", key=f"add_{version}_photo")
        submitted = st.form_submit_button("Simpan produk", type="primary", icon=":material/add:",
                                          width="stretch")

    if submitted:
        try:
            product_service.create_product(
                store_id, values,
                image_bytes=photo.getvalue() if photo else None,
                image_name=photo.name if photo else None,
            )
        except ValidationError as error:
            flash.show_errors(error)
        except Exception as error:  # noqa: BLE001
            flash.show_unexpected_error(error)
        else:
            st.session_state["add_form_version"] = version + 1
            flash.set_flash(f"Produk {values['product_name'].strip()} berhasil ditambahkan "
                            "dan sudah tampil di Marketplace.")
            st.rerun()

# ---------------------------------------------------------------------------
# 5. Tab Profil Toko
# ---------------------------------------------------------------------------
with tab_profile:
    st.caption(f"Akun: {user['email']} · WhatsApp saat ini: {format_whatsapp_display(store['whatsapp'])}")
    with st.form("store_profile_form"):
        store_name = st.text_input("Nama toko", value=store["store_name"], max_chars=80)
        col1, col2 = st.columns(2)
        whatsapp = col1.text_input("Nomor WhatsApp", value="0" + store["whatsapp"][2:],
                                   help="Boleh ditulis 08..., +62..., atau 62...")
        phone = col2.text_input("Telepon lain (opsional)", value=store["phone"] or "")
        address = st.text_input("Alamat toko", value=store["address"], max_chars=255)
        city = st.text_input("Kota/Kabupaten", value=store["city"], max_chars=60)
        description = st.text_area("Deskripsi toko (opsional)", value=store["description"] or "",
                                   max_chars=config.DESCRIPTION_MAX)
        saved = st.form_submit_button("Simpan profil", type="primary", width="stretch")

    if saved:
        form = {"store_name": store_name, "whatsapp": whatsapp, "phone": phone,
                "address": address, "city": city, "description": description}
        try:
            updated = seller_service.update_store_profile(store_id, form)
        except ValidationError as error:
            flash.show_errors(error)
        except Exception as error:  # noqa: BLE001
            flash.show_unexpected_error(error)
        else:
            auth_state.update_store_name(updated["store_name"])
            flash.set_flash("Profil toko berhasil disimpan.")
            st.rerun()
