"""Génère les icônes de la PWA et de l'application de bureau."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PWA = ROOT / "docs" / "app" / "icons"
DESKTOP = ROOT / "desktop" / "build"
PWA.mkdir(parents=True, exist_ok=True)
DESKTOP.mkdir(parents=True, exist_ok=True)


def gradient(size: int) -> Image.Image:
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x / size + y / size) / 2
            r = int(15 + (31 - 15) * t)
            g = int(61 + (157 - 61) * t)
            b = int(51 + (122 - 51) * t)
            px[x, y] = (r, g, b)
    return img


def draw_icon(size: int, padding: int = 0) -> Image.Image:
    scale = 4
    S = size * scale
    img = gradient(S)
    draw = ImageDraw.Draw(img, "RGBA")
    # Halo
    for radius, alpha in ((S * 0.48, 26), (S * 0.36, 30), (S * 0.24, 34)):
        draw.ellipse(
            (S / 2 - radius, S / 2 - radius, S / 2 + radius, S / 2 + radius),
            fill=(255, 255, 255, alpha),
        )
    # Double hélice
    pad = padding * scale
    top, bottom = pad + S * 0.18, S - pad - S * 0.18
    width = max(2, int(S * 0.035))
    steps = 160
    left, right = [], []
    amp = S * 0.15
    for i in range(steps + 1):
        y = top + (bottom - top) * i / steps
        phase = i / steps * math.pi * 3.2
        left.append((S / 2 + amp * math.sin(phase), y))
        right.append((S / 2 + amp * math.sin(phase + math.pi), y))
    draw.line(left, fill=(255, 255, 255, 245), width=width, joint="curve")
    draw.line(right, fill=(160, 245, 214, 235), width=width, joint="curve")
    # Barreaux
    for i in range(0, steps + 1, 13):
        a, b = left[i], right[i]
        draw.line([a, b], fill=(255, 255, 255, 120), width=max(2, width // 2))
    # Point central
    r = S * 0.026
    draw.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=(255, 255, 255, 235))

    img = img.resize((size, size), Image.LANCZOS)
    # Coins arrondis pour l'icône "any"
    if padding == 0:
        mask = Image.new("L", (size, size), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.22), fill=255)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        return out
    return img.convert("RGBA")


def main() -> None:
    draw_icon(192).save(PWA / "icon-192.png")
    draw_icon(512).save(PWA / "icon-512.png")
    draw_icon(512, padding=52).save(PWA / "maskable-512.png")
    draw_icon(180).save(PWA / "apple-touch-icon.png")
    draw_icon(1024).save(DESKTOP / "icon.png")
    print("Icônes générées dans docs/app/icons et desktop/build/icon.png")


if __name__ == "__main__":
    main()
