#!/usr/bin/env python3
"""무한매수법 V4 아이콘·스플래시 생성기.

필요 패키지: Pillow, numpy
    pip install pillow numpy
실행:
    python3 scripts/make_icons.py

생성 결과
  - docs/icon-192.png, docs/icon-512.png   (PWA 아이콘, maskable 겸용)
  - android-assets/...                      (Capacitor Android 템플릿에 덮어쓸 런처 아이콘·스플래시)
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
ANDROID = os.path.join(ROOT, "android-assets")

BG_FROM = (21, 26, 36)      # #151A24  (앱 히어로 카드와 같은 톤)
BG_TO = (41, 52, 72)        # #293448
SPLASH_BG = (15, 16, 19)    # #0F1013
LAUNCHER_BG = "#151A24"
TRACK_BASE = (255, 255, 255, 42)
TRACK_C1 = np.array([52, 211, 153])   # #34D399
TRACK_C2 = np.array([96, 165, 250])   # #60A5FA

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]

MIPMAPS = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FOREGROUNDS = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
SPLASHES = {
    "drawable/splash.png": (480, 320),
    "drawable-land-mdpi/splash.png": (480, 320),
    "drawable-land-hdpi/splash.png": (800, 480),
    "drawable-land-xhdpi/splash.png": (1280, 720),
    "drawable-land-xxhdpi/splash.png": (1600, 960),
    "drawable-land-xxxhdpi/splash.png": (1920, 1280),
    "drawable-port-mdpi/splash.png": (320, 480),
    "drawable-port-hdpi/splash.png": (480, 800),
    "drawable-port-xhdpi/splash.png": (720, 1280),
    "drawable-port-xxhdpi/splash.png": (960, 1600),
    "drawable-port-xxxhdpi/splash.png": (1280, 1920),
}


def find_font():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    raise SystemExit("굵은 라틴 폰트를 찾지 못했습니다. FONT_CANDIDATES에 경로를 추가해 주세요.")


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(
        [0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255
    )
    return m


def circle_mask(size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, size[0] - 1, size[1] - 1], fill=255)
    return m


def make_background(size):
    """대각선 그라데이션 배경 (불투명)."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    t = (x + y) / (2.0 * (size - 1))
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    for i in range(3):
        arr[:, :, i] = (BG_FROM[i] + (BG_TO[i] - BG_FROM[i]) * t).astype(np.uint8)
    arr[:, :, 3] = 255
    return Image.fromarray(arr, "RGBA")


def draw_glyph(img, scale=1.0, font_path=None):
    """V4 글자 + T-트랙 진행바 글리프를 img 중앙에 그린다 (1024 기준 좌표, scale로 확대/축소)."""
    size = img.size[0]
    k = size / 1024.0
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))

    def pt(x, y):
        return ((512 + (x - 512) * scale) * k, (512 + (y - 512) * scale) * k)

    def rrect(x0, y0, x1, y1, radius, fill):
        a, b = pt(x0, y0)
        c, d = pt(x1, y1)
        ImageDraw.Draw(overlay).rounded_rectangle(
            [a, b, c, d], radius=radius * scale * k, fill=fill
        )

    draw = ImageDraw.Draw(overlay)
    font = ImageFont.truetype(font_path or find_font(), max(1, int(300 * scale * k)))
    tx, ty = pt(512, 392)
    draw.text((tx, ty), "V4", font=font, fill=(255, 255, 255, 255), anchor="mm")

    # 트랙 바탕 (전체 폭)
    rrect(250, 636, 774, 706, 35, TRACK_BASE)

    # 75% 채워진 진행바 (민트 → 블루 그라데이션)
    gx0, gy0 = pt(250, 636)
    gx1, gy1 = pt(250 + 524 * 0.75, 706)
    w = max(1, int(round(gx1 - gx0)))
    h = max(1, int(round(gy1 - gy0)))
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)
    grad = np.zeros((h, w, 4), dtype=np.uint8)
    for i in range(3):
        grad[:, :, i] = (TRACK_C1[i] + (TRACK_C2[i] - TRACK_C1[i]) * t).astype(np.uint8)[None, :]
    grad[:, :, 3] = 255
    gimg = Image.fromarray(grad, "RGBA")
    mask = rounded_mask((w, h), max(1, int(round(35 * scale * k))))
    overlay.paste(gimg, (int(round(gx0)), int(round(gy0))), mask)

    # 가운데 틱 (전반/후반 경계)
    rrect(507, 606, 517, 736, 5, (255, 255, 255, 150))

    img.alpha_composite(overlay)


def full_icon(size, font_path=None):
    master = make_background(1024)
    draw_glyph(master, 1.0, font_path)
    return master.resize((size, size), Image.LANCZOS)


def glyph_only(size, scale=0.92, font_path=None):
    master = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw_glyph(master, scale, font_path)
    return master.resize((size, size), Image.LANCZOS)


def main():
    font_path = find_font()
    os.makedirs(DOCS, exist_ok=True)

    # 1) PWA 아이콘 (배경 불투명 전체 채움 → any + maskable 겸용)
    master_full = make_background(1024)
    draw_glyph(master_full, 1.0, font_path)
    for px in (192, 512):
        master_full.resize((px, px), Image.LANCZOS).save(
            os.path.join(DOCS, "icon-%d.png" % px), optimize=True
        )

    # 2) Android 런처 아이콘
    for dpi, px in MIPMAPS.items():
        d = os.path.join(ANDROID, "mipmap-" + dpi)
        os.makedirs(d, exist_ok=True)
        icon = master_full.resize((px, px), Image.LANCZOS)
        icon.save(os.path.join(d, "ic_launcher.png"), optimize=True)
        rnd = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        rnd.paste(icon, (0, 0), circle_mask((px, px)))
        rnd.save(os.path.join(d, "ic_launcher_round.png"), optimize=True)

    # 3) Android adaptive icon 전경 (투명 배경 + 안전 영역 중앙 글리프)
    for dpi, px in FOREGROUNDS.items():
        d = os.path.join(ANDROID, "mipmap-" + dpi)
        os.makedirs(d, exist_ok=True)
        glyph_only(px, 0.92, font_path).save(
            os.path.join(d, "ic_launcher_foreground.png"), optimize=True
        )

    # 4) adaptive icon 배경색
    vdir = os.path.join(ANDROID, "values")
    os.makedirs(vdir, exist_ok=True)
    with open(os.path.join(vdir, "ic_launcher_background.xml"), "w", encoding="utf-8") as f:
        f.write(
            "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
            "<resources>\n"
            "    <color name=\"ic_launcher_background\">%s</color>\n"
            "</resources>\n" % LAUNCHER_BG
        )

    # 5) 스플래시 (어두운 배경 + 중앙 글리프)
    for rel, (w, h) in SPLASHES.items():
        path = os.path.join(ANDROID, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        canvas = Image.new("RGB", (w, h), SPLASH_BG)
        gsize = max(64, int(min(w, h) * 0.52))
        g = glyph_only(gsize, 1.0, font_path)
        canvas.paste(g, ((w - gsize) // 2, (h - gsize) // 2), g)
        canvas.save(path, optimize=True)

    print("생성 완료: docs/icon-192.png, docs/icon-512.png, android-assets/*")


if __name__ == "__main__":
    main()
