"""Local document OCR with structured invoice extraction."""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

MAX_PIXELS = 30_000_000
MAX_BYTES = 20_000_000
FORMATS = {"PNG", "JPEG", "TIFF", "BMP", "WEBP"}


def preprocess(source: Path, destination: Path) -> None:
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("input is larger than 20 MB")
    with Image.open(source) as image:
        if image.format not in FORMATS:
            raise ValueError("unsupported image format")
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("image exceeds 30 megapixels")
        image = ImageOps.exif_transpose(image).convert("L")
        image = ImageOps.autocontrast(image)
        if max(image.size) < 1200:
            scale = 1200 / max(image.size)
            image = image.resize(tuple(round(dim * scale) for dim in image.size), Image.Resampling.LANCZOS)
        image.save(destination, "PNG")


def parse_tsv(raw: str) -> tuple[str, list[dict]]:
    lines: dict[tuple[str, ...], list[str]] = {}
    words = []
    for row in csv.DictReader(io.StringIO(raw), delimiter="\t"):
        text = (row.get("text") or "").strip()
        if row.get("level") != "5" or not text:
            continue
        confidence = float(row["conf"])
        if confidence < 0:
            continue
        line = tuple(row[k] for k in ("page_num", "block_num", "par_num", "line_num"))
        lines.setdefault(line, []).append(text)
        words.append({"text": text, "confidence": round(confidence, 2),
                      "box": [int(row[k]) for k in ("left", "top", "width", "height")]})
    return "\n".join(" ".join(parts) for parts in lines.values()), words


def extract_fields(text: str) -> dict:
    patterns = {
        "invoice_number": r"(?im)^\s*invoice\s*(?:number|no\.?|#|id)\s*[:#]?\s*([A-Z0-9][A-Z0-9\-]*)\s*$",
        "date": r"(?im)^\s*(?:invoice\s+)?date\s*:?\s*(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4})\s*$",
        "total": r"(?im)^\s*(?:grand\s+total|amount\s+due|total)\s*:?\s*((?:USD\s*|\$\s*)?\d[\d,]*\.\d{2})\s*$",
    }
    result = {}
    for label, pattern in patterns.items():
        match = re.search(pattern, text)
        result[label] = match.group(1).strip() if match else None
    return result


def process(source: Path, language: str = "eng") -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_]+(?:\+[A-Za-z0-9_]+)*", language):
        raise ValueError("invalid language code")
    binary = shutil.which("tesseract")
    if not binary:
        raise RuntimeError("Tesseract is not installed or not on PATH")
    with tempfile.TemporaryDirectory(prefix="ocr-") as tmp:
        prepared = Path(tmp) / "prepared.png"
        preprocess(source, prepared)
        result = subprocess.run([binary, str(prepared), "stdout", "-l", language, "--psm", "6", "tsv"],
                                capture_output=True, text=True, check=True, timeout=45)
        text, words = parse_tsv(result.stdout)
        return {"fields": extract_fields(text), "text": text, "words": words,
                "mean_word_confidence": round(sum(w["confidence"] for w in words) / len(words), 2) if words else None,
                "coordinate_space": "preprocessed image"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--language", default="eng")
    args = parser.parse_args()
    try:
        result = process(args.image, args.language)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
