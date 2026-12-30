"""Generate a synthetic invoice; no personal or employer records are used."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

EXPECTED = {"invoice_number": "INV-12345", "date": "2025-01-31", "total": "$1,234.56"}


def generate(path: Path) -> None:
    image = Image.new("RGB", (1300, 650), "white")
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 48)
    except OSError:
        font = ImageFont.load_default(size=48)
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(["SYNTHETIC INVOICE", "Invoice number: INV-12345", "Date: 2025-01-31",
                                  "Subtotal: $1,200.00", "Total: $1,234.56"]):
        draw.text((75, 60 + index * 95), line, fill="black", font=font)
    image.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    generate(parser.parse_args().output)
