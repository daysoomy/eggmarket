"""
database/demo_images.py - Menggambar foto contoh telur dengan Pillow.

Dipakai oleh seed.py supaya data contoh punya foto, tanpa perlu
mengunduh gambar dari internet. Setiap kategori punya warna telur sendiri.
"""

import random
from io import BytesIO

from PIL import Image, ImageDraw, ImageFilter

# Warna (kulit telur, bintik) per kategori
EGG_STYLES = {
    "Telur Ayam Ras": {"shell": (196, 136, 92), "spots": None, "size": 1.0},
    "Telur Ayam Kampung": {"shell": (238, 214, 186), "spots": None, "size": 0.85},
    "Telur Bebek": {"shell": (196, 222, 210), "spots": None, "size": 1.1},
    "Telur Puyuh": {"shell": (226, 214, 190), "spots": (92, 70, 52), "size": 0.55},
    "Telur Asin": {"shell": (170, 205, 196), "spots": (240, 242, 236), "size": 1.1, "density": 0.25},
    "Telur Omega": {"shell": (186, 124, 84), "spots": None, "size": 1.0},
    "Lainnya": {"shell": (230, 200, 160), "spots": None, "size": 0.9},
}

BACKGROUNDS = [(255, 248, 231), (243, 233, 210), (250, 240, 220), (236, 244, 236)]


def _lighter(color, amount):
    return tuple(min(255, int(c + (255 - c) * amount)) for c in color)


def _darker(color, amount):
    return tuple(max(0, int(c * (1 - amount))) for c in color)


def _draw_egg(base: Image.Image, cx, cy, width, height, style, rng):
    """Gambar satu telur: bayangan, badan telur, kilau, dan (opsional) bintik.

    Telur digambar di potongan kecil (patch) lalu ditempel ke kanvas,
    supaya efek blur tidak perlu diproses di seluruh gambar (jauh lebih cepat).
    """
    pad = int(width * 0.4)
    patch_w, patch_h = int(width + 2 * pad), int(height * 1.2 + 2 * pad)
    left, top = int(cx - width / 2 - pad), int(cy - height / 2 - pad)
    # koordinat lokal di dalam patch
    lx, ly = cx - left, cy - top

    shadow = Image.new("RGBA", (patch_w, patch_h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        (lx - width * 0.55, ly + height * 0.32, lx + width * 0.55, ly + height * 0.62),
        fill=(60, 45, 30, 70),
    )
    patch = shadow.filter(ImageFilter.GaussianBlur(width * 0.08))

    egg = Image.new("RGBA", (patch_w, patch_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(egg)
    shell = style["shell"]
    box = (lx - width / 2, ly - height / 2, lx + width / 2, ly + height / 2)
    draw.ellipse(box, fill=_darker(shell, 0.12) + (255,))
    # sisi terang (cahaya dari kiri atas)
    draw.ellipse(
        (box[0] + width * 0.04, box[1] + height * 0.02, box[2] - width * 0.1, box[3] - height * 0.08),
        fill=shell + (255,),
    )
    draw.ellipse(
        (lx - width * 0.28, ly - height * 0.36, lx - width * 0.02, ly - height * 0.08),
        fill=_lighter(shell, 0.55) + (200,),
    )
    if style["spots"]:
        density = style.get("density", 1.0)
        for _ in range(int((width * height / 900) * density) + 6):
            sx = rng.uniform(box[0] + width * 0.15, box[2] - width * 0.15)
            sy = rng.uniform(box[1] + height * 0.12, box[3] - height * 0.12)
            r = rng.uniform(width * 0.015, width * 0.05)
            draw.ellipse((sx - r, sy - r * 0.8, sx + r, sy + r * 0.8), fill=style["spots"] + (230,))
    patch.alpha_composite(egg.filter(ImageFilter.GaussianBlur(0.6)))
    base.alpha_composite(patch, dest=(left, top))


def make_egg_image(category: str, seed: int = 0, size=(800, 600)) -> bytes:
    """Buat foto contoh untuk satu kategori. Hasil berupa bytes PNG."""
    rng = random.Random(seed)
    style = EGG_STYLES.get(category, EGG_STYLES["Lainnya"])
    scale = 2  # digambar 2x lebih besar lalu diperkecil agar tepinya halus
    width, height = size[0] * scale, size[1] * scale

    bg = BACKGROUNDS[seed % len(BACKGROUNDS)]
    canvas = Image.new("RGBA", (width, height), bg + (255,))
    # alas (seperti nampan) berwarna sedikit lebih gelap
    ImageDraw.Draw(canvas).rounded_rectangle(
        (width * 0.06, height * 0.2, width * 0.94, height * 0.92),
        radius=int(height * 0.06),
        fill=_darker(bg, 0.06) + (255,),
    )

    egg_w = 150 * scale * style["size"]
    egg_h = egg_w * 1.3
    cols = max(3, int((width * 0.8) // (egg_w * 1.15)))
    rows = max(2, int((height * 0.62) // (egg_h * 1.05)))
    start_x = width / 2 - (cols - 1) * egg_w * 1.15 / 2
    start_y = height * 0.56 - (rows - 1) * egg_h * 1.02 / 2
    for row in range(rows):
        for col in range(cols):
            jitter_x = rng.uniform(-6, 6) * scale
            jitter_y = rng.uniform(-4, 4) * scale
            _draw_egg(
                canvas,
                start_x + col * egg_w * 1.15 + jitter_x,
                start_y + row * egg_h * 1.02 + jitter_y,
                egg_w,
                egg_h,
                style,
                rng,
            )

    image = canvas.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()
