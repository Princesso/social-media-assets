#!/usr/bin/env python3
"""Screenshot an allowed public page into a framed post image.

Allowed sources only (see posting-playbook.md, Images): her own tweets (@PrincesOluebube),
her own public GitHub work (Princesso), official public pages (OWASP, GitHub docs/advisories,
CVE/NVD, UK ICO, vendor docs). Never other people's tweets/posts. Never edit what a page shows;
only crop and frame it. Crop out personal data, tokens and secrets.

Uses a headless Chrome launched here (Playwright + system google-chrome); never the desktop browser.

Usage:
  venv-tools/bin/python tools/screenshot.py URL OUT.png --size 1200x675 \
      [--selector CSS] [--text "Heading text to scroll to"] [--hide CSS,CSS] \
      [--from-text "Start text" --to-text "End text" --clip-width 600]
      [--source-label "genai.owasp.org"] [--viewport 1280x900] [--raw]

Default output is framed: plum background, the screenshot as a card, a source label (the domain)
and the Princess Bube footer. --raw saves the plain crop resized to --size.
"""
import argparse, io, os, sys
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_post_image import BG, BG2, ACC, TXT, MUTED, font, gradient, footer, save_small

CHROME = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")

def capture(url, selector=None, text=None, hide=None, viewport=(1280, 900), clip_h=None,
            from_text=None, to_text=None, clip_w=None, pad=20):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": viewport[0], "height": viewport[1]}, device_scale_factor=2)
        pg.goto(url, wait_until="networkidle", timeout=60000)
        css = "".join(f"{h}{{display:none!important}}" for h in (hide or []))
        # common cookie banners / sticky headers
        css += "#onetrust-banner-sdk,.cookie-banner,.cc-window,[id*=cookie i][class*=banner i]{display:none!important}"
        pg.add_style_tag(content=css)
        pg.wait_for_timeout(800)
        if from_text:
            a = pg.get_by_text(from_text, exact=False).first.bounding_box()
            z = pg.get_by_text(to_text, exact=False).first.bounding_box() if to_text else a
            sy = pg.evaluate("window.scrollY")
            x0 = max(0, a["x"] - pad); y0 = a["y"] + sy - pad
            w = clip_w or (max(a["x"] + a["width"], z["x"] + z["width"]) - a["x"] + 2 * pad)
            h = z["y"] + z["height"] - a["y"] + 2 * pad
            png = pg.screenshot(full_page=True, clip={"x": x0, "y": y0, "width": w, "height": h})
        elif selector:
            el = pg.locator(selector).first
            el.scroll_into_view_if_needed()
            png = el.screenshot()
        elif text:
            el = pg.get_by_text(text, exact=False).first
            el.scroll_into_view_if_needed()
            box = el.bounding_box()
            pg.evaluate("y => window.scrollTo(0, Math.max(0, y - 40))", box["y"] + pg.evaluate("window.scrollY"))
            pg.wait_for_timeout(400)
            png = pg.screenshot()
        else:
            png = pg.screenshot()
        b.close()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if clip_h:
        im = im.crop((0, 0, im.width, min(im.height, clip_h * 2)))
    return im

def frame(shot, size, label):
    W, H = size
    im = gradient(W, H); d = ImageDraw.Draw(im)
    M = 56; top = 70; bottom = 120
    d.text((M, 26), label.upper(), font=font("SemiBold", 24), fill=ACC)
    aw, ah = W - 2 * M, H - top - bottom
    s = min(aw / shot.width, ah / shot.height)
    sh = shot.resize((int(shot.width * s), int(shot.height * s)), Image.LANCZOS)
    x = (W - sh.width) // 2; y = top + (ah - sh.height) // 2
    shadow = Image.new("RGBA", (sh.width + 30, sh.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([15, 15, sh.width + 15, sh.height + 15], 18, fill=(0, 0, 0, 120))
    im.paste(shadow.filter(ImageFilter.GaussianBlur(10)), (x - 15, y - 9), shadow.filter(ImageFilter.GaussianBlur(10)))
    mask = Image.new("L", sh.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sh.width, sh.height], 14, fill=255)
    im.paste(sh, (x, y), mask)
    footer(im, M, H)
    return im

def main():
    a = argparse.ArgumentParser()
    a.add_argument("url"); a.add_argument("out")
    a.add_argument("--size", default="1200x675")
    a.add_argument("--selector"); a.add_argument("--text"); a.add_argument("--hide", default="")
    a.add_argument("--source-label"); a.add_argument("--viewport", default="1280x900")
    a.add_argument("--clip-height", type=int, help="keep only the top N CSS px of the capture")
    a.add_argument("--from-text", help="clip from the element containing this text...")
    a.add_argument("--to-text", help="...to the element containing this text")
    a.add_argument("--clip-width", type=float, help="clip width in CSS px for --from-text mode")
    a.add_argument("--raw", action="store_true")
    o = a.parse_args()
    W, H = map(int, o.size.split("x")); vw, vh = map(int, o.viewport.split("x"))
    shot = capture(o.url, o.selector, o.text, [h for h in o.hide.split(",") if h], (vw, vh), o.clip_height,
                   o.from_text, o.to_text, o.clip_width)
    label = o.source_label or ("Source: " + urlparse(o.url).netloc)
    im = shot.resize((W, H)) if o.raw else frame(shot, (W, H), label)
    save_small(im, o.out); print(o.out, os.path.getsize(o.out), "bytes")

if __name__ == "__main__": main()
