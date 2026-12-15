#!/usr/bin/env python3
"""Render a supporting image for a LinkedIn / X post in the Princess Bube style
(plum gradient, coral accents, Poppins + DejaVu Sans Mono, "Princess Bube" footer).

Card kinds:
  checklist  title + numbered or bulleted items
  code       title + code block (+ optional caption)
  statement  big statement + optional sub line

Usage:
  python3 tools/make_post_image.py spec.json            # one spec or a list of specs
  python3 tools/make_post_image.py --kind checklist --title "..." --item "..." --item "..." \
      --label "Femtech privacy" --size 1200x1200 --out posts/2026-12-15-slug.png

Spec keys: out, size ("1200x675" for X, "1200x1200" or "1200x675" for LinkedIn), kind, label,
title, items[], numbered (bool, default true), code, lang_label, caption, sub.
Output: PNG under 1 MB (auto-quantised if needed). Only render facts that are in the post.
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont

POP = "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-%s.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG, BG2 = (36, 16, 54), (58, 26, 84)
ACC, TXT, MUTED = (255, 111, 145), (255, 255, 255), (214, 196, 230)
CODEBG, CODETXT = (22, 10, 34), (240, 232, 248)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def font(w, s): return ImageFont.truetype(POP % w, s)
def mono(s): return ImageFont.truetype(MONO, s)

def gradient(W, H):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(BG[k] + (BG2[k] - BG[k]) * t) for k in range(3)))
    return im

def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else:
                if cur: out.append(cur)
                cur = w
        out.append(cur)
    return out

def footer(im, M, H):
    d = ImageDraw.Draw(im); W = im.width
    d.line([(M, H - 92), (W - M, H - 92)], fill=(110, 80, 140), width=2)
    d.text((M, H - 74), "Princess Bube", font=font("SemiBold", 28), fill=TXT)
    tag = "Secure software · Femtech · DevRel"; f = font("Regular", 22)
    d.text((W - M - d.textlength(tag, font=f), H - 68), tag, font=f, fill=MUTED)

def header(d, M, label, y=48):
    d.rectangle([M, y, M + 90, y + 8], fill=ACC)
    d.text((M, y + 22), label.upper(), font=font("SemiBold", 24), fill=ACC)
    return y + 80

def body(spec, W, H, M, avail, scale):
    """Draw title + body on a transparent layer; return (layer, used_height)."""
    layer = Image.new("RGBA", (W, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    kind = spec.get("kind", "checklist"); maxw = W - 2 * M; y = 0
    tsize = int((56 if H <= 700 else 72) * scale); tf = font("Bold", tsize)
    for ln in wrap(d, spec.get("title", ""), tf, maxw):
        d.text((M, y), ln, font=tf, fill=TXT); y += int(tsize * 1.2)
    y += int(30 * scale)
    if kind == "checklist":
        numbered = spec.get("numbered", True)
        s = int((44 if H <= 700 else 48) * scale); f = font("Regular", s); nf = font("Bold", s); ind = int(s * 1.9)
        for i, it in enumerate(spec["items"], 1):
            lines = wrap(d, it, f, maxw - ind)
            d.text((M, y), f"{i}" if numbered else "•", font=nf, fill=ACC)
            for j, ln in enumerate(lines): d.text((M + ind, y + j * int(s * 1.3)), ln, font=f, fill=TXT)
            y += len(lines) * int(s * 1.3) + int(s * 0.6)
    elif kind == "code":
        code = spec["code"].rstrip("\n").split("\n")
        s = int((30 if H <= 700 else 36) * scale)
        while s > 14 and max(d.textlength(l, font=mono(s)) for l in code) > maxw - 64: s -= 1
        mf = mono(s); lh = int(s * 1.45); bh = len(code) * lh + 74
        d.rounded_rectangle([M, y, W - M, y + bh], 18, fill=CODEBG + (255,), outline=(90, 60, 120), width=2)
        for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([M + 22 + k * 26, y + 16, M + 36 + k * 26, y + 30], fill=c)
        if spec.get("lang_label"):
            lf = font("SemiBold", 22); lt = spec["lang_label"]
            d.text((W - M - 24 - d.textlength(lt, font=lf), y + 10), lt, font=lf, fill=MUTED)
        cy = y + 52
        for l in code: d.text((M + 32, cy), l, font=mf, fill=CODETXT); cy += lh
        y += bh + int(26 * scale)
        if spec.get("caption"):
            cs = int(32 * scale); capf = font("Regular", cs)
            for ln in wrap(d, spec["caption"], capf, maxw): d.text((M, y), ln, font=capf, fill=MUTED); y += int(cs * 1.35)
    elif kind == "statement" and spec.get("sub"):
        cs = int(36 * scale); f = font("Regular", cs)
        for ln in wrap(d, spec["sub"], f, maxw): d.text((M, y), ln, font=f, fill=MUTED); y += int(cs * 1.35)
    return layer, y

def card(spec):
    W, H = map(int, spec.get("size", "1200x675").split("x"))
    im = gradient(W, H).convert("RGBA"); d = ImageDraw.Draw(im)
    M = 64 if W >= 1200 else 48
    top = header(d, M, spec.get("label", "Princess Bube")); bottom = H - 120
    avail = bottom - top
    for scale in [1.0, 0.92, 0.85, 0.78, 0.72, 0.66, 0.6, 0.55, 0.5]:
        layer, used = body(spec, W, H, M, avail, scale)
        if used <= avail: break
    off = top + max(0, (avail - used) // 2)
    im.alpha_composite(layer.crop((0, 0, W, H - off)), (0, off))
    im = im.convert("RGB"); footer(im, M, H)
    return im

def save_small(im, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out, "PNG", optimize=True)
    if os.path.getsize(out) > 950_000:
        im.convert("P", palette=Image.ADAPTIVE, colors=256).save(out, "PNG", optimize=True)
    if os.path.getsize(out) > 1_000_000:
        raise SystemExit(f"{out} is still over 1 MB")

def main():
    a = argparse.ArgumentParser()
    a.add_argument("spec", nargs="?")
    a.add_argument("--kind", default="checklist"); a.add_argument("--title", default="")
    a.add_argument("--item", action="append", default=[]); a.add_argument("--label", default="Princess Bube")
    a.add_argument("--code"); a.add_argument("--caption"); a.add_argument("--size", default="1200x675")
    a.add_argument("--out")
    o = a.parse_args()
    specs = json.load(open(o.spec)) if o.spec else [dict(kind=o.kind, title=o.title, items=o.item, label=o.label,
                                                         code=o.code, caption=o.caption, size=o.size, out=o.out)]
    if isinstance(specs, dict): specs = [specs]
    for s in specs:
        out = s["out"] if os.path.isabs(s["out"]) else os.path.join(ROOT, s["out"])
        save_small(card(s), out); print(out, os.path.getsize(out), "bytes")

if __name__ == "__main__": main()
