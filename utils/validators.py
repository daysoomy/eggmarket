"""
utils/validators.py - Memeriksa dan merapikan input dari form.

Setiap fungsi validate_*:
1. merapikan data (hapus spasi berlebih, ubah format nomor, dsb.),
2. mengumpulkan SEMUA kesalahan dalam satu daftar,
3. melempar ValidationError jika ada kesalahan, atau
   mengembalikan data yang sudah bersih jika semuanya benar.
"""

import re

import config
from utils.exceptions import ValidationError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


# ---------------------------------------------------------------------------
# Fungsi bantu kecil
# ---------------------------------------------------------------------------
def clean_text(value) -> str:
    """Ubah ke teks, buang spasi di awal/akhir, dan rapatkan spasi ganda."""
    if value is None:
        return ""
    return " ".join(str(value).split())


def clean_multiline(value) -> str:
    """Untuk deskripsi: pertahankan baris baru, buang spasi di awal/akhir."""
    if value is None:
        return ""
    return str(value).strip()


def _check_length(value: str, label: str, length_range: tuple, errors: list) -> None:
    low, high = length_range
    if len(value) < low:
        errors.append(f"{label} minimal {low} karakter.")
    elif len(value) > high:
        errors.append(f"{label} maksimal {high} karakter.")


def _to_int(value, label: str, errors: list):
    """Ubah input menjadi bilangan bulat. Menolak angka desimal seperti 2.5."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        errors.append(f"{label} harus berupa angka.")
        return None
    if not number.is_integer():
        errors.append(f"{label} harus bilangan bulat.")
        return None
    return int(number)


# ---------------------------------------------------------------------------
# Format khusus
# ---------------------------------------------------------------------------
def normalize_email(email) -> str:
    return clean_text(email).lower()


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email)) and len(email) <= 254


def normalize_whatsapp(raw):
    """Ubah berbagai cara menulis nomor menjadi format 62xxxxxxxxxx.

    Contoh: "0812-3456-7890", "+62 812 3456 7890", "6281234567890"
    semuanya menjadi "6281234567890". Mengembalikan None jika tidak valid.
    """
    digits = re.sub(r"\D", "", str(raw or ""))
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    elif digits.startswith("8"):
        digits = "62" + digits
    if not digits.startswith("628"):
        return None
    if not 10 <= len(digits) <= 15:
        return None
    return digits


def normalize_phone(raw):
    """Telepon biasa (opsional). Boleh nomor rumah/kantor, hanya angka dan +."""
    text = clean_text(raw)
    if not text:
        return None
    digits = re.sub(r"\D", "", text)
    if not 8 <= len(digits) <= 15:
        return False  # False = diisi tapi salah, berbeda dengan None = kosong
    return ("+" if text.startswith("+") else "") + digits


def normalize_city(raw) -> str:
    """'  kota   MALANG ' menjadi 'Kota Malang'."""
    return " ".join(word.capitalize() for word in clean_text(raw).split())


# ---------------------------------------------------------------------------
# Validasi per form
# ---------------------------------------------------------------------------
def validate_password(password: str, confirm: str, errors: list) -> None:
    password = password or ""
    low, high = config.PASSWORD_LEN
    if len(password) < low:
        errors.append(f"Password minimal {low} karakter.")
    elif len(password) > high:
        errors.append(f"Password maksimal {high} karakter.")
    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        errors.append("Password harus berisi huruf dan angka.")
    if password != (confirm or ""):
        errors.append("Konfirmasi password tidak sama.")


def validate_store(form: dict, errors: list = None) -> dict:
    """Periksa data toko. Dipakai saat registrasi dan saat edit profil toko."""
    own_errors = errors is None
    errors = [] if errors is None else errors

    store_name = clean_text(form.get("store_name"))
    _check_length(store_name, "Nama toko", config.STORE_NAME_LEN, errors)

    whatsapp = normalize_whatsapp(form.get("whatsapp"))
    if whatsapp is None:
        errors.append("Nomor WhatsApp tidak valid. Contoh yang benar: 081234567890.")

    phone = normalize_phone(form.get("phone"))
    if phone is False:
        errors.append("Nomor telepon tidak valid (8-15 digit angka).")
        phone = None

    address = clean_text(form.get("address"))
    _check_length(address, "Alamat", config.ADDRESS_LEN, errors)

    city = normalize_city(form.get("city"))
    _check_length(city, "Kota", config.CITY_LEN, errors)

    description = clean_multiline(form.get("description"))
    if len(description) > config.DESCRIPTION_MAX:
        errors.append(f"Deskripsi toko maksimal {config.DESCRIPTION_MAX} karakter.")

    if own_errors and errors:
        raise ValidationError(errors)
    return {
        "store_name": store_name,
        "whatsapp": whatsapp,
        "phone": phone,
        "address": address,
        "city": city,
        "description": description or None,
    }


def validate_registration(form: dict):
    """Periksa form registrasi. Mengembalikan (data_user, data_toko)."""
    errors = []

    name = clean_text(form.get("name"))
    _check_length(name, "Nama lengkap", config.NAME_LEN, errors)

    email = normalize_email(form.get("email"))
    if not is_valid_email(email):
        errors.append("Format email tidak valid.")

    validate_password(form.get("password"), form.get("confirm_password"), errors)
    store_data = validate_store(form, errors)

    if errors:
        raise ValidationError(errors)
    user_data = {"name": name, "email": email, "password": form["password"]}
    return user_data, store_data


def validate_product(form: dict) -> dict:
    """Periksa data produk dari form Tambah/Edit Produk."""
    errors = []

    product_name = clean_text(form.get("product_name"))
    _check_length(product_name, "Nama produk", config.PRODUCT_NAME_LEN, errors)

    category = form.get("category")
    if category not in config.CATEGORIES:
        errors.append("Pilih kategori dari daftar yang tersedia.")

    unit = form.get("unit")
    if unit not in config.UNITS:
        errors.append("Pilih satuan dari daftar yang tersedia.")

    price = _to_int(form.get("price"), "Harga", errors)
    if price is not None:
        low, high = config.PRICE_RANGE
        if not low <= price <= high:
            errors.append(f"Harga harus antara Rp{low:,} dan Rp{high:,}.".replace(",", "."))

    stock = _to_int(form.get("stock"), "Stok", errors)
    if stock is not None:
        low, high = config.STOCK_RANGE
        if not low <= stock <= high:
            errors.append(f"Stok harus antara {low} dan {high:,}.".replace(",", "."))

    description = clean_multiline(form.get("description"))
    if len(description) > config.DESCRIPTION_MAX:
        errors.append(f"Deskripsi maksimal {config.DESCRIPTION_MAX} karakter.")

    if errors:
        raise ValidationError(errors)
    return {
        "product_name": product_name,
        "category": category,
        "unit": unit,
        "price": price,
        "stock": stock,
        "description": description or None,
    }
