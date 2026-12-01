#!/usr/bin/env python3
"""Render TikTok carousel slides (1080x1920 JPG) from carousels.json.
Usage: python3 tools/make_carousel.py [carousel_id ...]
Output: tiktok/<carousel_id>/NN.jpg
"""
import json, sys, os, textwrap
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-%s.ttf"
W, H = 1080, 1920
BG, BG2, ACC, TXT, MUTED = (36, 16, 54), (58, 26, 84), (255, 111, 145), (255, 255, 255), (214, 196, 230)
def font(w, s): return ImageFont.truetype(F % w, s)
def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines
def draw_block(d, lines, f, x, y, fill, gap=1.25):
    asc = f.size
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill); y += int(asc * gap)
    return y
def slide(c, i, n, s, out):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for yy in range(H):  # vertical gradient
        t = yy / H; d.line([(0, yy), (W, yy)], fill=tuple(int(BG[k] + (BG2[k] - BG[k]) * t) for k in range(3)))
    M = 96
    d.rectangle([M, 150, M + 120, 162], fill=ACC)
    d.text((M, 185), c["label"].upper(), font=font("SemiBold", 34), fill=ACC)
    kind = s.get("kind", "point")
    if kind == "hook":
        f = font("Bold", 96); lines = wrap(d, s["title"], f, W - 2 * M)
        y = 520; y = draw_block(d, lines, f, M, y, TXT, 1.18)
        if s.get("body"):
            y += 50; draw_block(d, wrap(d, s["body"], font("Regular", 48), W - 2 * M), font("Regular", 48), M, y, MUTED, 1.4)
        d.text((M, H - 330), "Swipe for more  >>", font=font("SemiBold", 44), fill=ACC)
    elif kind == "cta":
        f = font("Bold", 84); y = 560
        y = draw_block(d, wrap(d, s["title"], f, W - 2 * M), f, M, y, TXT, 1.2) + 50
        draw_block(d, wrap(d, s["body"], font("Regular", 48), W - 2 * M), font("Regular", 48), M, y, MUTED, 1.4)
    else:
        num = s.get("num")
        y = 460
        if num:
            d.text((M, y), f"{num:02d}", font=font("Bold", 170), fill=ACC); y += 250
        f = font("Bold", 76); y = draw_block(d, wrap(d, s["title"], f, W - 2 * M), f, M, y, TXT, 1.2) + 45
        draw_block(d, wrap(d, s["body"], font("Regular", 48), W - 2 * M), font("Regular", 48), M, y, MUTED, 1.42)
    # footer
    d.line([(M, H - 220), (W - M, H - 220)], fill=(110, 80, 140), width=2)
    d.text((M, H - 190), "Princess Bube", font=font("SemiBold", 38), fill=TXT)
    d.text((M, H - 140), "Secure software \u00b7 Femtech", font=font("Regular", 30), fill=MUTED)
    pg = f"{i}/{n}"; pf = font("SemiBold", 36)
    d.text((W - M - d.textlength(pg, font=pf), H - 180), pg, font=pf, fill=MUTED)
    im.save(out, "JPEG", quality=90, optimize=True)
def main():
    data = json.load(open(os.path.join(ROOT, "carousels.json")))
    want = sys.argv[1:] or [c["id"] for c in data]
    for c in data:
        if c["id"] not in want: continue
        od = os.path.join(ROOT, "tiktok", c["id"]); os.makedirs(od, exist_ok=True)
        n = len(c["slides"])
        for i, s in enumerate(c["slides"], 1): slide(c, i, n, s, os.path.join(od, f"{i:02d}.jpg"))
        print(c["id"], n, "slides ->", od)
if __name__ == "__main__": main()
