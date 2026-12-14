"""Create a print-ready branded QR without altering its encoded modules."""

from math import sin, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.graphics.barcode.qr import QrCodeWidget


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
URL = "https://laestacion365.com/"
W, H = 1748, 2480  # A5 at approximately 300 dpi

BLUE = "#3185AF"
DEEP_BLUE = "#226A91"
GREEN = "#5EA83F"
LIME = "#B8F637"
PALE_BLUE = "#E7F4F9"
PALE_GREEN = "#EAF5E6"
WHITE = "#FFFFFF"


def wave(draw: ImageDraw.ImageDraw, y: int, amplitude: int, period: int, color: str, down: bool = True) -> None:
    points = [(x, int(y + amplitude * sin(2 * pi * x / period))) for x in range(0, W + 11, 10)]
    edge = [(W, H), (0, H)] if down else [(W, 0), (0, 0)]
    draw.polygon(points + edge, fill=color)


def centered(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, fill: str) -> None:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (right - left)) / 2, y - top), text, font=font, fill=fill)


def draw_qr(draw: ImageDraw.ImageDraw, left: int, top: int, cell: int = 30, border: int = 4) -> int:
    widget = QrCodeWidget(URL, barLevel="H")
    widget.qr.make()
    modules = widget.qr.modules
    size = (len(modules) + border * 2) * cell
    # This white square provides the mandatory quiet zone around the QR.
    draw.rectangle((left, top, left + size - 1, top + size - 1), fill=WHITE)
    for row, values in enumerate(modules):
        for col, dark in enumerate(values):
            if dark:
                x = left + (col + border) * cell
                y = top + (row + border) * cell
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill="#101B1B")
    return size


def main() -> None:
    img = Image.new("RGB", (W, H), PALE_GREEN)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, W, 530), fill=PALE_BLUE)
    wave(draw, 450, 35, 700, PALE_GREEN)
    # Slim brand accents and soft circles, kept away from the QR.
    draw.rectangle((0, 0, W, 19), fill=BLUE)
    draw.ellipse((-140, 120, 220, 480), outline="#CAE5F0", width=5)
    draw.ellipse((1530, 90, 1900, 460), outline="#CDEABB", width=5)

    font_dir = ROOT / "public" / "fonts"
    title_font = ImageFont.truetype(font_dir / "movesans-bold.otf", 112)
    sub_font = ImageFont.truetype(font_dir / "Montserrat-VariableFont_wght.ttf", 42)
    url_font = ImageFont.truetype(font_dir / "Montserrat-VariableFont_wght.ttf", 42)
    sub_font.set_variation_by_name("Medium")
    url_font.set_variation_by_name("SemiBold")

    centered(draw, "ESCANEA LA CARTA", 197, title_font, DEEP_BLUE)
    centered(draw, "Menú del día  ·  Platos a la carta", 345, sub_font, "#3A6A63")
    draw.rounded_rectangle((721, 422, 1027, 434), radius=6, fill=LIME)

    # Separate white card with a low-key shadow. The code remains pure dark-on-white.
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle((146, 505, 1602, 2315), radius=64, fill=(35, 89, 67, 46))
    shadow = shadow.filter(ImageFilter.GaussianBlur(34))
    img = Image.alpha_composite(img.convert("RGBA"), shadow)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((146, 488, 1602, 2298), radius=64, fill=WHITE, outline="#CDE4CD", width=3)

    qr_size = draw_qr(draw, 259, 550)
    assert qr_size == 1230

    logo = Image.open(ROOT / "public" / "brand" / "logo-full.png").convert("RGBA")
    logo.thumbnail((970, 390), Image.Resampling.LANCZOS)
    img.alpha_composite(logo, ((W - logo.width) // 2, 1848))

    draw = ImageDraw.Draw(img)
    centered(draw, "laestacion365.com", 2373, url_font, DEEP_BLUE)
    wave(draw, 2470, 11, 580, BLUE)
    draw.rectangle((0, H - 13, W, H), fill=BLUE)

    result = img.convert("RGB")
    result.save(OUT / "QR-La-Estacion-365-con-diseno.png", optimize=True, dpi=(300, 300))
    result.save(OUT / "QR-La-Estacion-365-con-diseno.pdf", "PDF", resolution=300)


if __name__ == "__main__":
    main()
