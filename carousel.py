"""Render a social carousel from deck.json: PNG per slide, one PDF, and a contact sheet."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont

def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else lines

def fit(draw, text, path, width, max_h, start, floor=28):
    """Largest font size (from start down to floor) whose wrapped text fits in width x max_h."""
    for size in range(start, floor - 1, -2):
        f = ImageFont.truetype(path, size); lines = wrap(draw, text, f, width)
        if len(lines) * int(size * 1.25) <= max_h: return f, lines, int(size * 1.25)
    raise ValueError(f"text does not fit: {text[:40]}")

def slide(t, s, i, n):
    W, H = t["size"]; m = t["margin"]; im = Image.new("RGB", (W, H), t["bg"]); d = ImageDraw.Draw(im)
    small = ImageFont.truetype(t["font"], 30)
    d.rectangle([m, m, m + 120, m + 12], fill=t["accent"])
    tf, tl, th = fit(d, s["title"], t["font_bold"], W - 2 * m, 520, 104 if s["kind"] != "point" else 84)
    y = m + 80
    if s["kind"] == "point":
        d.text((m, y), f"{i - 1:02d}", font=ImageFont.truetype(t["font_bold"], 64), fill=t["accent"]); y += 110
    for ln in tl: d.text((m, y), ln, font=tf, fill=t["fg"]); y += th
    y += 50
    bf, bl, bh = fit(d, s["body"], t["font"], W - 2 * m, H - y - 220, 48)
    for ln in bl: d.text((m, y), ln, font=bf, fill=t["muted"] if s["kind"] != "cta" else t["accent"]); y += bh
    d.text((m, H - m - 30), t["handle"], font=small, fill=t["muted"])
    label = "swipe →" if i < n else f"{i}/{n}"
    d.text((W - m - d.textlength(label, font=small), H - m - 30), label, font=small, fill=t["accent"] if i < n else t["muted"])
    for k in range(n):  # progress dots
        x = W // 2 - (n * 28) // 2 + k * 28
        d.ellipse([x, H - m - 18, x + 12, H - m - 6], fill=t["accent"] if k == i - 1 else t["muted"])
    return im

def render(deck_path="deck.json", out="out"):
    deck = json.load(open(deck_path)); t = deck["theme"]; n = len(deck["slides"]); os.makedirs(out, exist_ok=True)
    ims = [slide(t, s, i + 1, n) for i, s in enumerate(deck["slides"])]
    for i, im in enumerate(ims, 1): im.save(f"{out}/slide-{i:02d}.png")
    ims[0].save(f"{out}/carousel.pdf", save_all=True, append_images=ims[1:])
    th = [im.resize((270, 338)) for im in ims]; sheet = Image.new("RGB", (270 * n + 10 * (n + 1), 358), "#222")
    for k, im in enumerate(th): sheet.paste(im, (10 + k * 280, 10))
    sheet.save(f"{out}/contact-sheet.png"); return ims

if __name__ == "__main__":
    ims = render(*sys.argv[1:]); print(f"rendered {len(ims)} slides")
