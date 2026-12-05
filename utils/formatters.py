"""
utils/formatters.py - Mengubah data mentah menjadi teks yang enak dibaca.
"""

from datetime import datetime, timedelta, timezone

# WIB = UTC+7. Ditulis manual supaya tidak butuh paket zona waktu tambahan
# (di Windows, modul zoneinfo butuh paket tzdata).
WIB = timezone(timedelta(hours=7), name="WIB")

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def format_rupiah(amount) -> str:
    """28000 -> 'Rp28.000'"""
    try:
        return "Rp" + f"{int(amount):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "Rp-"


def format_price_unit(price, unit: str) -> str:
    """(28000, 'kg') -> 'Rp28.000 / kg'"""
    return f"{format_rupiah(price)} / {unit}"


def format_stock(stock, unit: str) -> str:
    """(50, 'kg') -> '50 kg', (0, 'kg') -> 'Stok habis'"""
    if not stock:
        return "Stok habis"
    return f"{int(stock):,} {unit}".replace(",", ".")


def to_wib(utc_text):
    """Ubah teks waktu UTC dari SQLite ('2026-12-05 12:40:00') ke datetime WIB."""
    if not utc_text:
        return None
    try:
        moment = datetime.strptime(str(utc_text)[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    return moment.replace(tzinfo=timezone.utc).astimezone(WIB)


def format_datetime(utc_text) -> str:
    """'2026-12-05 12:40:00' (UTC) -> '5 Des 2026, 19:40 WIB'"""
    moment = to_wib(utc_text)
    if moment is None:
        return "-"
    return f"{moment.day} {_MONTHS[moment.month - 1]} {moment.year}, {moment:%H:%M} WIB"


def format_whatsapp_display(number: str) -> str:
    """'6281234567890' -> '+62 812-3456-7890' (lebih mudah dibaca)."""
    if not number or not number.startswith("62"):
        return number or "-"
    local = number[2:]
    parts = [local[:3], local[3:7], local[7:]]
    return "+62 " + "-".join(part for part in parts if part)
