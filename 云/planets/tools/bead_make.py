#!/usr/bin/env python3
"""小耳朵肚里那颗磨圆的铜珠子，包里的小图 → art/items/copper_bead.png"""
from pathlib import Path
from PIL import Image
P = {"a": "f3c08a", "b": "cf7f4a", "c": "a4532f", "d": "6d2f22", "h": "3b1512"}
A = ["..abb...", ".aabbbc.", "aabhhbcc", "abbhhbcc", "bbbbbccd", "bbbbcccd", ".bcccdd.", "..cddd.."]
im = Image.new("RGBA", (8, 8))
for y, r in enumerate(A):
    for x, c in enumerate(r):
        if c != ".": im.putpixel((x, y), tuple(int(P[c][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
im.save(Path(__file__).resolve().parent.parent / "art/items/copper_bead.png")
