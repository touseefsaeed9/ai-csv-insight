#!/usr/bin/env python3
"""Generate cover.png for the Day 2 post (requires Pillow)."""

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 630


def load_font(size: int, bold: bool = False):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main() -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)
    # Vertical gradient: deep navy to teal
    for y in range(HEIGHT):
        t = y / HEIGHT
        draw.line(
            [(0, y), (WIDTH, y)],
            fill=(int(10 + 0 * t), int(25 + 60 * t), int(60 + 60 * t)),
        )
    # Simple bar-chart motif on the right
    bars = [180, 300, 230, 380, 290]
    x = 800
    for h in bars:
        draw.rounded_rectangle(
            [x, HEIGHT - 120 - h, x + 56, HEIGHT - 120],
            radius=10,
            fill=(45, 212, 191),
        )
        x += 76
    draw.line([(780, HEIGHT - 120), (1180, HEIGHT - 120)], fill=(148, 197, 255), width=4)

    draw.text((70, 90), "DAY 2", font=load_font(44, bold=True), fill=(45, 212, 191))
    draw.text((70, 160), "AI CSV Insight", font=load_font(84, bold=True), fill=(255, 255, 255))
    draw.text(
        (70, 280),
        "Understand any CSV file in seconds.",
        font=load_font(36),
        fill=(203, 225, 255),
    )
    draw.text(
        (70, 340),
        "Types • Missing values • Stats • Warnings",
        font=load_font(32),
        fill=(148, 197, 255),
    )
    draw.text(
        (70, 500),
        "Python • No API key • No dependencies",
        font=load_font(30, bold=True),
        fill=(255, 255, 255),
    )
    img.save("cover.png")
    print("cover.png written")


if __name__ == "__main__":
    main()
