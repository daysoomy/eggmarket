"""
components/flash.py - Pesan singkat yang muncul SETELAH pindah halaman.

Contoh: setelah login berhasil, kita pindah ke Dashboard lalu menampilkan
"Selamat datang". Pesan disimpan dulu di session_state, lalu ditampilkan
dan dihapus di halaman berikutnya.
"""

import logging

import streamlit as st

_FLASH_KEY = "_flash_message"
logger = logging.getLogger("eggmarket")


def set_flash(message: str, kind: str = "success") -> None:
    """kind: 'success', 'info', 'warning', atau 'error'."""
    st.session_state[_FLASH_KEY] = (kind, message)


def show_flash() -> None:
    item = st.session_state.pop(_FLASH_KEY, None)
    if not item:
        return
    kind, message = item
    icons = {
        "success": ":material/check_circle:",
        "info": ":material/info:",
        "warning": ":material/warning:",
        "error": ":material/error:",
    }
    show = getattr(st, kind, st.info)
    show(message, icon=icons.get(kind))


def show_errors(error) -> None:
    """Tampilkan semua pesan dari ValidationError sebagai satu kotak merah."""
    messages = getattr(error, "messages", [str(error)])
    if len(messages) == 1:
        st.error(messages[0], icon=":material/error:")
    else:
        st.error("Mohon periksa lagi:\n\n" + "\n".join(f"- {m}" for m in messages),
                 icon=":material/error:")


def show_unexpected_error(error: Exception) -> None:
    """Untuk error yang tidak terduga (misalnya database terkunci).
    Pengguna melihat pesan ramah; detail teknisnya dicetak di terminal."""
    logger.error("Kesalahan tak terduga", exc_info=error)
    st.error("Terjadi kesalahan tak terduga. Silakan coba lagi. "
             "Detail teknis tercatat di terminal tempat aplikasi dijalankan.",
             icon=":material/error:")
