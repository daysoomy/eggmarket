"""
utils/image_utils.py - Memeriksa, memperkecil, menyimpan, dan menghapus foto produk.

Langkah keamanan saat menyimpan foto:
1. Cek ekstensi file (hanya jpg, jpeg, png, webp).
2. Cek ukuran file (maksimal 2 MB).
3. Buka dengan Pillow untuk memastikan isinya benar-benar gambar.
4. Simpan ulang sebagai JPEG dengan nama acak. Menyimpan ulang membuang
   data tersembunyi di file asli, dan nama acak mencegah file saling
   menimpa atau nama file aneh seperti "../../app.py".
"""

import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

import config
from utils.exceptions import ValidationError

_ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def _to_rgb(image: Image.Image) -> Image.Image:
    """JPEG tidak mendukung transparansi, jadi latar transparan diganti putih."""
    has_alpha = image.mode in ("RGBA", "LA") or (
        image.mode == "P" and "transparency" in image.info
    )
    if has_alpha:
        image = image.convert("RGBA")
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.getchannel("A"))
        return background
    return image.convert("RGB")


def open_valid_image(file_bytes: bytes, filename: str) -> Image.Image:
    """Periksa file unggahan. Mengembalikan objek gambar Pillow yang siap diolah."""
    extension = Path(filename or "").suffix.lower().lstrip(".")
    if extension not in config.ALLOWED_IMAGE_EXTENSIONS:
        allowed = ", ".join(config.ALLOWED_IMAGE_EXTENSIONS).upper()
        raise ValidationError(f"Format foto harus {allowed}.")
    if not file_bytes:
        raise ValidationError("File foto kosong.")
    if len(file_bytes) > config.MAX_IMAGE_SIZE_BYTES:
        raise ValidationError(f"Ukuran foto maksimal {config.MAX_IMAGE_SIZE_MB} MB.")

    try:
        # verify() memeriksa apakah file rusak, tapi setelah itu gambar
        # tidak bisa dipakai lagi. Karena itu gambar dibuka dua kali.
        with Image.open(BytesIO(file_bytes)) as probe:
            probe.verify()
        image = Image.open(BytesIO(file_bytes))
        image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise ValidationError("File yang diunggah bukan gambar yang valid.") from None

    if image.format not in _ALLOWED_FORMATS:
        raise ValidationError("Isi file bukan JPG, PNG, atau WEBP.")
    return image


def save_product_image(file_bytes: bytes, filename: str) -> str:
    """Validasi lalu simpan foto. Mengembalikan path relatif untuk database,
    contoh: 'uploads/products/3f2a9c1e....jpg'."""
    image = open_valid_image(file_bytes, filename)
    image = ImageOps.exif_transpose(image)  # putar sesuai orientasi kamera HP
    image = _to_rgb(image)
    image.thumbnail((config.IMAGE_MAX_SIDE, config.IMAGE_MAX_SIDE))

    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_name = f"{uuid.uuid4().hex}.jpg"
    image.save(config.UPLOAD_DIR / file_name, "JPEG", quality=85, optimize=True)

    relative = config.UPLOAD_DIR.relative_to(config.STORAGE_DIR) / file_name
    return relative.as_posix()  # pakai "/" agar sama di Windows dan Linux


def _safe_upload_path(relative_path: str):
    """Ubah path relatif menjadi path lengkap, HANYA jika berada di folder uploads.
    Ini mencegah penghapusan/pembacaan file di luar folder uploads."""
    if not relative_path:
        return None
    full_path = (config.STORAGE_DIR / relative_path).resolve()
    if not full_path.is_relative_to(config.UPLOAD_DIR.resolve()):
        return None
    return full_path


def delete_product_image(relative_path: str) -> None:
    """Hapus file foto. Tidak error jika file sudah tidak ada."""
    full_path = _safe_upload_path(relative_path)
    if full_path is None:
        return
    try:
        full_path.unlink(missing_ok=True)
    except OSError:
        pass  # gagal menghapus foto lama tidak boleh menggagalkan proses utama


def resolve_image_path(relative_path: str) -> Path:
    """Path foto yang bisa ditampilkan. Jika foto tidak ada, pakai placeholder."""
    full_path = _safe_upload_path(relative_path)
    if full_path is not None and full_path.exists():
        return full_path
    return config.PLACEHOLDER_IMAGE


def make_thumbnail_bytes(path: Path, size=config.THUMBNAIL_SIZE) -> bytes:
    """Potong foto menjadi rasio 4:3 yang seragam untuk kartu produk."""
    with Image.open(path) as image:
        thumb = ImageOps.fit(_to_rgb(image), size, method=Image.Resampling.LANCZOS)
    buffer = BytesIO()
    thumb.save(buffer, "JPEG", quality=85)
    return buffer.getvalue()
