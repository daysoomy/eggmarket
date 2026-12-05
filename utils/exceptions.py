"""
utils/exceptions.py - Jenis-jenis error milik EggMarket.

Dengan error buatan sendiri, halaman bisa membedakan:
- kesalahan input pengguna (tampilkan pesannya), dan
- error tak terduga (tampilkan pesan umum, detailnya di terminal).
"""


class EggMarketError(Exception):
    """Induk semua error milik aplikasi."""


class ValidationError(EggMarketError):
    """Input pengguna tidak valid. Bisa berisi beberapa pesan sekaligus."""

    def __init__(self, messages):
        if isinstance(messages, str):
            messages = [messages]
        self.messages = list(messages)
        super().__init__("; ".join(self.messages))


class NotFoundError(EggMarketError):
    """Data yang dicari tidak ada (atau bukan milik pengguna ini)."""
