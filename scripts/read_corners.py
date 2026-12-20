"""Read the column numbers in the page corners: crop the corner boxes found in the ALTO, OCR them with a
general print model (single-line mode), return {leaf: (left, right)} with None for unreadable digits.

usage: python3 read_corners.py <jp2_dir> <alto_dir> --first N --last M
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

from ocr_volume import leaf_path
from ocrlib import corner_boxes, parse_alto

PAD = 6


def to_int(text: str):
    digits = re.sub(r"\D", "", text or "")
    return int(digits) if 1 <= len(digits) <= 4 else None


def tesseract_digits(png: Path) -> "int | None":
    r = subprocess.run(["tesseract", str(png), "-", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789"],
                       capture_output=True, text=True)
    return to_int(r.stdout)


def read_corners(jp2_dir: Path, alto_dir: Path, first: int, last: int) -> dict:
    """{leaf: (left, right)}. Tesseract (digits only) beat the Kraken models on Migne's numerals; ~60% of
    individual numbers are exact, the rest are typical 1/4 confusions, which voting across leaves absorbs."""
    out = {}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for k in range(first, last + 1):
            alto = alto_dir / f"{k:04d}.alto.xml"
            if not alto.exists():
                continue
            W, H, lines = parse_alto(alto.read_text())
            im = Image.open(leaf_path(jp2_dir, k)).convert("L")
            pair = []
            for side, b in zip("LR", corner_boxes(lines, W, H)):
                if not b:
                    pair.append(None)
                    continue
                png = d / f"{k:04d}{side}.png"
                ImageOps.autocontrast(im.crop((max(0, b.x - PAD), max(0, b.y - PAD), b.x + b.w + PAD, b.y + b.h + PAD))).save(png)
                pair.append(tesseract_digits(png))
            out[k] = tuple(pair)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("jp2_dir"); ap.add_argument("alto_dir")
    ap.add_argument("--first", type=int, required=True); ap.add_argument("--last", type=int, required=True)
    a = ap.parse_args()
    print(json.dumps(read_corners(Path(a.jp2_dir), Path(a.alto_dir), a.first, a.last)))
