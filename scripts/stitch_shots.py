#!/usr/bin/env python3
"""Stitch viewport captures of docs/shot.html (1920x945 viewport, stage 1080 wide) into a 1080x1920 JPEG.

Usage: stitch_shots.py OUT.jpg SCROLL:PNG [SCROLL:PNG ...]   (pastes in the order given)
"""
import sys
from PIL import Image

W, H = 1080, 1920

def main():
    out = sys.argv[1]
    canvas = Image.new("RGB", (W, H), (6, 19, 31))
    for spec in sys.argv[2:]:
        y_s, png = spec.split(":", 1)
        y = int(y_s)
        im = Image.open(png).convert("RGB")
        crop = im.crop((0, 0, W, im.height))
        dy = max(0, -y)
        canvas.paste(crop, (0, y + dy))
    canvas.save(out, quality=92, subsampling=0, optimize=True)
    print("wrote", out, canvas.size)

if __name__ == "__main__":
    main()
