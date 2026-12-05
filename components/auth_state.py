"""
components/auth_state.py - Mengelola status login di st.session_state.

st.session_state adalah "memori" milik satu tab browser. Isinya bertahan
selama tab itu terbuka, tetapi hilang jika halaman di-refresh.
"""

import time

import streamlit as st

import config
from components import flash, routes

_AUTH_KEY = "auth"
_FAILED_KEY = "login_failed_count"
_LOCK_KEY = "login_locked_until"


def current_user():
    """Data penjual yang sedang login (dict), atau None jika belum login."""
    return st.session_state.get(_AUTH_KEY)


def is_logged_in() -> bool:
    return current_user() is not None


def login(session_data: dict) -> None:
    st.session_state[_AUTH_KEY] = session_data
    reset_failed_attempts()


def logout() -> None:
    """Hapus semua data sesi (status login, filter, dsb.)."""
    st.session_state.clear()


def update_store_name(store_name: str) -> None:
    """Dipanggil setelah profil toko diubah, agar nama di header ikut berubah."""
    if is_logged_in():
        st.session_state[_AUTH_KEY]["store_name"] = store_name


def require_login() -> dict:
    """Taruh di baris awal halaman khusus penjual.
    Jika belum login, pengunjung dipindahkan ke halaman Masuk."""
    user = current_user()
    if user is None:
        flash.set_flash("Silakan masuk dulu untuk membuka Dashboard.", "info")
        st.switch_page(routes.LOGIN)
    return user


# ---------------------------------------------------------------------------
# Pembatasan percobaan login (sederhana, per tab browser)
# ---------------------------------------------------------------------------
def seconds_until_unlock() -> int:
    locked_until = st.session_state.get(_LOCK_KEY, 0)
    return max(0, int(locked_until - time.time()))


def register_failed_attempt() -> None:
    count = st.session_state.get(_FAILED_KEY, 0) + 1
    st.session_state[_FAILED_KEY] = count
    if count >= config.MAX_LOGIN_ATTEMPTS:
        st.session_state[_LOCK_KEY] = time.time() + config.LOGIN_LOCK_SECONDS
        st.session_state[_FAILED_KEY] = 0


def reset_failed_attempts() -> None:
    st.session_state.pop(_FAILED_KEY, None)
    st.session_state.pop(_LOCK_KEY, None)
