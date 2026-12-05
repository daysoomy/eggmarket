"""
utils/whatsapp.py - Membuat link WhatsApp (wa.me) dan link Google Maps.

Nomor WhatsApp SELALU diambil dari database toko, tidak pernah ditulis
langsung di kode.
"""

import re
from urllib.parse import quote

from utils.formatters import format_price_unit


def build_product_message(product: dict) -> str:
    """Pesan otomatis yang menyebut nama toko, nama produk, dan harganya."""
    price_text = format_price_unit(product["price"], product["unit"]).replace(" / ", "/")
    return (
        f"Halo {product['store_name']}, saya tertarik dengan {product['product_name']} "
        f"({price_text}) yang ada di EggMarket. Apakah masih tersedia?"
    )


def build_whatsapp_link(phone: str, message: str) -> str:
    """Gabungkan nomor dan pesan menjadi URL wa.me.

    quote(..., safe="") mengubah spasi, koma, garis miring, dsb. menjadi
    kode %XX supaya aman diletakkan di URL.
    """
    digits = re.sub(r"\D", "", phone or "")
    return f"https://wa.me/{digits}?text={quote(message, safe='')}"


def build_product_whatsapp_link(product: dict) -> str:
    """Link WhatsApp lengkap untuk satu produk (butuh kolom dari JOIN stores)."""
    return build_whatsapp_link(product["whatsapp"], build_product_message(product))


def build_store_whatsapp_link(store: dict) -> str:
    """Link WhatsApp umum ke toko, tanpa menyebut produk."""
    message = f"Halo {store['store_name']}, saya melihat toko Anda di EggMarket."
    return build_whatsapp_link(store["whatsapp"], message)


def build_maps_link(address: str, city: str) -> str:
    """Link pencarian Google Maps. Gratis dan tidak butuh API key."""
    query = ", ".join(part for part in [address, city] if part)
    return f"https://www.google.com/maps/search/?api=1&query={quote(query, safe='')}"
