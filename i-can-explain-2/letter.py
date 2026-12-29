"""Finish the exported art: python letter.py ART_DIR FONT_DIR (run once on fresh exports)

Paints the words on the three blank boards and turns Theo's glasses red on page 28.
"""
import io
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFont

RED, PURPLE = "#8e1616", "#5b2a86"
BOARDS = {  # page: (lines of (word, color), corners TL TR BR BL in pixels); "<" flips the letter after it
    15: ([[("NO GIRLS", RED)], [("ALLOWED", RED)]], [(760, 690), (1345, 565), (1400, 945), (825, 1075)]),
    22: ([[("FACTS 25\u00a2", PURPLE)]], [(660, 125), (1715, 52), (1715, 300), (668, 325)]),
    45: ([[("EVERYBODY ", "#c1272d"), ("ALLOWED", "#2b6cb0")], [("(KNOC<K ", "#2a9d5c"), ("FIRST)", "#7b3fa0")]], [(800, 1000), (1655, 1000), (1655, 1400), (800, 1400)]),
}


def bangers(fonts):
    f = TTFont(Path(fonts) / "bangers/files/bangers-latin-400-normal.woff2")
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    return buf.getvalue()


def lettering(lines, face):
    """The words on white, cropped tight, every line stretched to the same width."""
    font, rows = ImageFont.truetype(io.BytesIO(face), 300), []
    for line in lines:
        im, x = Image.new("RGB", (4000, 420), "white"), 40
        for word, color in line:
            flip = False
            for ch in word:
                if ch == "<":
                    flip = True
                    continue
                x += 45 * flip  # room for the flipped letter
                w = round(font.getlength(ch))
                tile = Image.new("RGB", (w + 60, 420), "white")
                ImageDraw.Draw(tile).text((30, 30), ch, font=font, fill=color)
                tile = tile.transpose(Image.FLIP_LEFT_RIGHT) if flip else tile
                im.paste(ImageChops.multiply(im.crop((x - 30, 0, x + w + 30, 420)), tile), (x - 30, 0))
                x, flip = x + w, False
        im = im.crop(ImageChops.invert(im).getbbox())
        rows.append(im.resize((1600, round(im.height * 1600 / im.width))))
    out = Image.new("RGB", (1600, sum(r.height for r in rows) + 40 * (len(rows) - 1)), "white")
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 40
    return out


def warp(im, size, quad):
    w, h = im.size
    a, b = [], []
    for (x, y), (u, v) in zip(quad, [(0, 0), (w, 0), (w, h), (0, h)]):
        a += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    k = np.linalg.solve(np.array(a, float), np.array(b, float))
    return im.transform(size, Image.PERSPECTIVE, tuple(k), Image.BICUBIC, fillcolor="white")


def main(art, fonts):
    face = bangers(fonts)
    for page, (lines, quad) in BOARDS.items():
        p = Path(art) / f"{page:04d}.jpg"
        im = Image.open(p).convert("RGB")
        ImageChops.multiply(im, warp(lettering(lines, face), im.size, quad)).save(p, quality=94, subsampling=0)
    p = Path(art) / "0028.jpg"
    im = np.array(Image.open(p).convert("RGB")).astype(int)
    box = im[880:1080, 1395:1610]  # Theo's face
    r, g, b = box[..., 0].copy(), box[..., 1].copy(), box[..., 2].copy()
    blue = (b > r + 45) & (b > 90)
    box[blue] = np.stack([b, r // 2, r // 2], -1)[blue]
    Image.fromarray(im.astype("uint8")).save(p, quality=94, subsampling=0)


if __name__ == "__main__":
    main(*sys.argv[1:3])
