"""Genera icon.png, icon.ico e icon.icns (requiere Pillow solo para regenerarlos)."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SIZE = 1024


def draw():
    scale = 4
    big = SIZE * scale
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    top, bottom = (79, 70, 229), (30, 27, 75)
    gradient = Image.new("RGBA", (1, big))
    for y in range(big):
        k = y / (big - 1)
        gradient.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(top, bottom)) + (255,))
    gradient = gradient.resize((big, big))
    mask = Image.new("L", (big, big), 0)
    margin = int(big * 0.07)
    ImageDraw.Draw(mask).rounded_rectangle((margin, margin, big - margin, big - margin), radius=int(big * 0.22),
                                           fill=255)
    img.paste(gradient, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # tarjeta (propuesta)
    card = (int(big * 0.25), int(big * 0.22), int(big * 0.75), int(big * 0.78))
    d.rounded_rectangle(card, radius=int(big * 0.06), fill=(255, 255, 255, 235))
    for i, width in enumerate((0.36, 0.28, 0.32)):
        y = int(big * (0.32 + i * 0.075))
        d.rounded_rectangle((int(big * 0.32), y, int(big * (0.32 + width)), y + int(big * 0.03)),
                            radius=int(big * 0.015), fill=(199, 210, 254, 255))
    # sello de aprobación
    cx, cy, r = int(big * 0.66), int(big * 0.66), int(big * 0.17)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(22, 163, 74, 255), outline=(255, 255, 255, 255),
              width=int(big * 0.025))
    w = int(big * 0.035)
    d.line([(cx - int(r * 0.45), cy + int(r * 0.02)), (cx - int(r * 0.1), cy + int(r * 0.38)),
            (cx + int(r * 0.5), cy - int(r * 0.35))], fill=(255, 255, 255, 255), width=w, joint="curve")
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    icon = draw()
    icon.resize((256, 256), Image.LANCZOS).save(HERE / "icon.png", optimize=False)
    icon.save(HERE / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    icon.save(HERE / "icon.icns")


if __name__ == "__main__":
    main()
