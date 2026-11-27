"""Render decorative image assets for the Magnum deck (Pillow)."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont, ImageEnhance

W = sys.argv[1]
C = os.path.join(W, "cand")
OUT = os.path.join(W, "assets")
os.makedirs(OUT, exist_ok=True)
DPI = 200
PINK = (245, 15, 100)
BURG = (74, 14, 35)
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"


def px(inch):
    return int(round(inch * DPI))


def load(name, tone=True):
    im = Image.open(os.path.join(C, name)).convert("RGB")
    if tone:  # unify look: slight warmth + contrast, touch of desaturation
        im = ImageEnhance.Color(im).enhance(0.92)
        im = ImageEnhance.Contrast(im).enhance(1.06)
    return im


def arch_mask(w, h):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    r = w // 2
    d.ellipse([0, 0, w - 1, 2 * r], fill=255)
    d.rectangle([0, r, w - 1, h - 1], fill=255)
    return m


def round_mask(w, h, rad):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    return m


def framed(name, w_in, h_in, shape="arch", glow=PINK, pad_in=0.35, border=10,
           focus=(0.5, 0.5), ring=None, out=None):
    """Photo in an arch/circle with white border + soft coloured glow.
    Returns path; the visible frame sits pad_in inside the PNG on every side."""
    w, h, pad = px(w_in), px(h_in), px(pad_in)
    photo = ImageOps.fit(load(name), (w, h), centering=focus)
    if shape == "arch":
        m = arch_mask(w, h)
    elif shape == "circle":
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).ellipse([0, 0, w - 1, h - 1], fill=255)
    else:
        m = round_mask(w, h, px(0.25))
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", canvas.size, glow + (0,))
        gm = Image.new("L", canvas.size, 0)
        gm.paste(m, (pad, pad + px(0.08)))
        gm = gm.filter(ImageFilter.GaussianBlur(px(0.16)))
        gm = gm.point(lambda v: int(v * 0.75))
        g.putalpha(gm)
        canvas = Image.alpha_composite(canvas, g)
    # white border = slightly bigger mask
    if border:
        bm = m.resize((w + 2 * border, h + 2 * border))
        white = Image.new("RGBA", bm.size, (255, 255, 255, 255))
        white.putalpha(bm)
        canvas.alpha_composite(white, (pad - border, pad - border))
    ph = photo.convert("RGBA")
    ph.putalpha(m)
    canvas.alpha_composite(ph, (pad, pad))
    if ring:  # thin outer burgundy hairline (editorial touch)
        rm = m.resize((w + 2 * border + 14, h + 2 * border + 14))
        edge = rm.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
        line = Image.new("RGBA", rm.size, ring + (255,))
        line.putalpha(edge)
        canvas.alpha_composite(line, (pad - border - 7, pad - border - 7))
    path = os.path.join(OUT, out)
    canvas.save(path)
    return path


def photo_text(text, name, h_in, out, tint=PINK, size_pt=None):
    """Big serif numerals filled with a photograph (editorial reference)."""
    fs = px(h_in) if size_pt is None else size_pt
    font = ImageFont.truetype(SERIF_B, fs)
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    m = Image.new("L", (tw + 20, th + 20), 0)
    ImageDraw.Draw(m).text((10 - bbox[0], 10 - bbox[1]), text, font=font, fill=255)
    photo = ImageOps.fit(load(name), m.size, centering=(0.5, 0.45))
    # tint toward brand colour a little
    over = Image.new("RGB", m.size, tint)
    photo = Image.blend(photo, over, 0.18)
    rgba = photo.convert("RGBA")
    rgba.putalpha(m)
    path = os.path.join(OUT, out)
    rgba.save(path)
    return path, (m.size[0] / DPI, m.size[1] / DPI)


def phone(name, w_in, h_in, out, focus=(0.5, 0.5)):
    """Phone mockup with photo screen (UGC-portfolio reference)."""
    w, h = px(w_in), px(h_in)
    pad = px(0.25)
    can = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    # shadow
    sh = Image.new("L", can.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + px(0.06), pad + w, pad + h + px(0.06)], px(0.28), fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(px(0.08)))
    shadow = Image.new("RGBA", can.size, BURG + (0,))
    shadow.putalpha(sh)
    can = Image.alpha_composite(can, shadow)
    d = ImageDraw.Draw(can)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], px(0.28), fill=(255, 255, 255, 255))
    b = px(0.07)
    sw, shh = w - 2 * b, h - 2 * b
    scr = ImageOps.fit(load(name), (sw, shh), centering=focus).convert("RGBA")
    scr.putalpha(round_mask(sw, shh, px(0.22)))
    can.alpha_composite(scr, (pad + b, pad + b))
    # notch
    d.rounded_rectangle([pad + w // 2 - px(0.22), pad + b + px(0.05), pad + w // 2 + px(0.22), pad + b + px(0.13)],
                        px(0.05), fill=(255, 255, 255, 235))
    # play button
    cx, cy, r = pad + w // 2, pad + h // 2, px(0.2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 10, 18, 150))
    d.polygon([(cx - r * 0.35, cy - r * 0.5), (cx - r * 0.35, cy + r * 0.5), (cx + r * 0.55, cy)], fill=(255, 255, 255, 255))
    path = os.path.join(OUT, out)
    can.save(path)
    return path


if __name__ == "__main__":
    framed("fresh_vegetables_sup_0.jpg", 3.3, 4.9, "arch", glow=(255, 255, 255), out="s1_arch.png", focus=(0.5, 0.5))
    print(photo_text("2007", "fresh_vegetables_sup_1.jpg", 1.55, "s2_2007.png"))
    framed("supermarket_aisle_1.jpg", 1.55, 1.55, "circle", out="s2_circle.png", focus=(0.45, 0.5))
    framed("shopping_cart_superm_2.jpg", 1.45, 1.9, "arch", out="s3_arch.png", focus=(0.5, 0.4))
    framed("fresh_vegetables_sup_3.jpg", 1.6, 1.6, "circle", out="s4_circle.png", focus=(0.55, 0.5))
    framed("shopping_cart_superm_0.jpg", 1.5, 1.5, "circle", out="s5_circle.png", focus=(0.5, 0.5), ring=BURG)
    framed("shopping_cart_superm_1.jpg", 2.3, 3.2, "arch", out="s6_arch.png", focus=(0.5, 0.5))
    framed("bakery_bread_shelf_3.jpg", 1.25, 1.25, "circle", out="s6_circle.png", focus=(0.5, 0.5))
    framed("warehouse_logistics__1.jpg", 1.35, 1.35, "circle", out="s7_circle.png", focus=(0.5, 0.5))
    phone("fresh_vegetables_sup_2.jpg", 0.95, 1.75, "s7_ph1.png", focus=(0.45, 0.5))
    phone("bakery_bread_shelf_0.jpg", 0.95, 1.75, "s7_ph2.png")
    phone("shopping_cart_superm_1.jpg", 0.95, 1.75, "s7_ph3.png", focus=(0.4, 0.5))
    framed("cashier_supermarket_0.jpg", 2.0, 2.75, "arch", out="s8_arch.png", focus=(0.3, 0.5))
    framed("warehouse_logistics__3.jpg", 1.2, 1.2, "circle", out="s8_circle.png", focus=(0.5, 0.5))
    framed("supermarket_aisle_1.jpg", 2.2, 3.05, "arch", out="s9_arch.png", focus=(0.6, 0.5))
    framed("fresh_vegetables_sup_1.jpg", 1.25, 1.25, "circle", glow=None, out="s10_circle.png")
    print("ok")
