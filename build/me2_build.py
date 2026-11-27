"""'Ашон туралы 10 факт' — self-intro deck copying the pink/BW collage reference style."""
import os, sys, math, random, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
from pptx import Presentation
from pptx.util import Inches

ROOT, IMGS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
WEB = os.path.join(ROOT, "web")
A = os.path.join(ROOT, "a2")
CUT = os.path.join(ROOT, "cut")
os.makedirs(A, exist_ok=True)
os.makedirs(CUT, exist_ok=True)
FONT = os.path.join(ROOT, "fonts", "comfortaa700.ttf")
DPI = 200
SW, SH = 13.333, 7.5
MAG = (214, 22, 98)
PINKL = (246, 176, 197)
HIL = (248, 196, 212)
DARK = (34, 34, 36)
GREYT = (120, 118, 120)
BGC = (241, 240, 239)

random.seed(4)


def save(im, name):
    p = os.path.join(A, name)
    im.save(p)
    return p


# ----------------------------------------------------------------- background with faint map contours
def make_bg():
    w, h = int(SW * 120), int(SH * 120)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    f = (np.sin(x / 130 + 0.5) * np.cos(y / 170) + 0.6 * np.sin((x + y) / 90 + 1.3) +
         0.35 * np.cos(x / 55 - y / 75) + 0.25 * np.sin(y / 40 + x / 210))
    bands = np.mod(f * 4.5, 1.0)
    edge = (np.abs(bands - 0.5) > 0.47).astype(np.float32)
    img = np.ones((h, w, 3), np.float32) * np.array(BGC, np.float32)
    line = np.array((222, 219, 218), np.float32)
    img = img * (1 - edge[..., None] * 0.9) + line * edge[..., None] * 0.9
    im = Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    return save(im, "bg.png")


# ----------------------------------------------------------------- text rendering (Comfortaa, condensed)
def _font(pt):
    return ImageFont.truetype(FONT, int(pt * DPI / 72 / 0.8))


def render_text(text, pt, color=DARK, cond=0.8, maxw_in=None, align="left", lh=1.18, hl=HIL, name=None,
                upper=False):
    """Rich text: **x** = pink highlighter, __x__ = magenta. Wrapped to maxw_in (inches)."""
    if upper:
        text = text.upper()
    f = _font(pt)
    # tokens
    toks = []
    for part in re.split(r"(\*\*.+?\*\*|__.+?__)", text):
        if not part:
            continue
        style = None
        if part.startswith("**"):
            style, part = "hl", part[2:-2]
        elif part.startswith("__"):
            style, part = "mag", part[2:-2]
        for line_i, seg in enumerate(part.split("\n")):
            if line_i:
                toks.append(("\n", None))
            for wd in re.split(r"(\s+)", seg):
                if wd:
                    toks.append((wd, style))
    maxw = (maxw_in * DPI / cond) if maxw_in else 10 ** 9
    lines, cur, cw = [], [], 0
    sp = f.getlength(" ")
    for wd, st in toks:
        if wd == "\n":
            lines.append(cur)
            cur, cw = [], 0
            continue
        if wd.isspace():
            if cur:
                cur.append((" ", st))
                cw += sp
            continue
        wl = f.getlength(wd)
        if cw + wl > maxw and cur:
            while cur and cur[-1][0] == " ":
                cur.pop()
            lines.append(cur)
            cur, cw = [], 0
        cur.append((wd, st))
        cw += wl
    if cur:
        lines.append(cur)
    asc, desc = f.getmetrics()
    lhp = int((asc + desc) * lh)
    widths = [sum(f.getlength(t) for t, _ in ln) for ln in lines]
    W = int(max(widths + [1])) + 40
    H = lhp * len(lines) + 30
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        x = 20 + (0 if align == "left" else (W - 40 - widths[i]) / (2 if align == "center" else 1))
        y = 12 + i * lhp
        # highlight pass
        xx = x
        for t, st in ln:
            tl = f.getlength(t)
            if st == "hl":
                d.rectangle([xx - 6, y + asc * 0.18, xx + tl + 6, y + asc + desc * 0.55], fill=hl + (255,))
            xx += tl
        xx = x
        for t, st in ln:
            d.text((xx, y), t, font=f, fill=(MAG if st == "mag" else color) + (255,))
            xx += f.getlength(t)
    im = im.resize((max(1, int(W * cond)), H), Image.LANCZOS)
    return save(im, name or f"tx_{abs(hash((text, pt, color, maxw_in, align)))}.png")


# ----------------------------------------------------------------- photo treatments
_session = None


def cutout(src_path, key, crop=None, model="isnet-general-use"):
    out = os.path.join(CUT, key + ".png")
    if os.path.exists(out):
        return Image.open(out)
    global _session
    from rembg import remove, new_session
    if _session is None:
        _session = {}
    if model not in _session:
        _session[model] = new_session(model)
    im = Image.open(src_path).convert("RGB")
    if crop:
        im = im.crop(crop)
    res = remove(im, session=_session[model])
    a = res.split()[3].point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.2))
    res.putalpha(a)
    res = res.crop(res.getbbox())
    res.save(out)
    return res


def bw(im, contrast=1.25, bright=1.02):
    rgb = im.convert("RGB")
    g = ImageOps.grayscale(rgb)
    g = ImageEnhance.Contrast(g).enhance(contrast)
    g = ImageEnhance.Brightness(g).enhance(bright)
    out = Image.merge("RGB", [g, g, g])
    if im.mode == "RGBA":
        out = out.convert("RGBA")
        out.putalpha(im.split()[3])
    return out


def sticker_bw(src, key, crop=None, outline=26, maxpx=1400, name=None, web=False, color=True, model="isnet-general-use"):
    path = os.path.join(WEB if web else IMGS, src)
    im = cutout(path, key, crop, model)
    s = min(1.0, maxpx / max(im.size))
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = bw(im) if color else im
    pad = outline + 30
    can = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    can.alpha_composite(im, (pad, pad))
    a = can.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(outline * 2 + 1))
    a = a.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 128 else 0)
    pink = Image.new("RGBA", can.size, PINKL + (255,))
    pink.putalpha(a)
    sh = Image.new("RGBA", can.size, (60, 40, 50, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.28)))
    out = Image.new("RGBA", can.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (6, 10))
    out.alpha_composite(pink)
    out.alpha_composite(can)
    return save(out, name or key + "_st.png")


def rect_bw(src, w_in, h_in, name, focus=(0.5, 0.5), crop=None, web=False, backing=True, back_off=(0.18, 0.16),
            torn=True, angle=0):
    im = Image.open(os.path.join(WEB if web else IMGS, src)).convert("RGB")
    if crop:
        im = im.crop(crop)
    w, h = int(w_in * DPI), int(h_in * DPI)
    ph = bw(ImageOps.fit(im, (w, h), centering=focus))
    ox, oy = int(back_off[0] * DPI), int(back_off[1] * DPI)
    pad = 40
    can = Image.new("RGBA", (w + abs(ox) + 2 * pad, h + abs(oy) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(can)
    if backing:
        # irregular pink backing (torn paper feel)
        bx, by = pad + max(ox, 0), pad + max(oy, 0)
        pts = []
        n = 26
        for i in range(n):
            t = i / n
            if t < 0.25:
                pts.append((bx + w * t * 4, by + random.uniform(-14, 14)))
            elif t < 0.5:
                pts.append((bx + w + random.uniform(-14, 14), by + h * (t - 0.25) * 4))
            elif t < 0.75:
                pts.append((bx + w * (1 - (t - 0.5) * 4), by + h + random.uniform(-14, 14)))
            else:
                pts.append((bx + random.uniform(-14, 14), by + h * (1 - (t - 0.75) * 4)))
        d.polygon(pts, fill=PINKL + (255,))
    px_, py_ = pad + max(-ox, 0), pad + max(-oy, 0)
    sh = Image.new("L", can.size, 0)
    ImageDraw.Draw(sh).rectangle([px_ + 6, py_ + 10, px_ + w + 6, py_ + h + 10], fill=80)
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    shi = Image.new("RGBA", can.size, (60, 40, 50, 0))
    shi.putalpha(sh)
    can = Image.alpha_composite(can, shi)
    can.paste(ph, (px_, py_))
    if angle:
        can = can.rotate(angle, resample=Image.BICUBIC, expand=True)
    return save(can, name)


def diag_bw(src, w_in, h_in, name, poly, focus=(0.5, 0.5), web=False):
    """Photo clipped to a polygon (fractions), like the dune shards in the reference."""
    im = Image.open(os.path.join(WEB if web else IMGS, src)).convert("RGB")
    w, h = int(w_in * DPI), int(h_in * DPI)
    ph = bw(ImageOps.fit(im, (w, h), centering=focus)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(x * w, y * h) for x, y in poly], fill=255)
    ph.putalpha(m)
    return save(ph, name)


def squiggle_arrow(name, w_in=1.1, h_in=0.6, flip=False, down=False):
    w, h = int(w_in * DPI), int(h_in * DPI)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(120):
        t = i / 119
        x = 14 + t * (w - 50)
        y = h * 0.5 + math.sin(t * math.pi * 1.0) * h * 0.1
        if 0.35 < t < 0.6:  # loop
            a = (t - 0.35) / 0.25 * 2 * math.pi
            x += math.sin(a) * h * 0.18
            y -= (1 - math.cos(a)) * h * 0.22
        pts.append((x, y))
    d.line(pts, fill=DARK + (255,), width=5, joint="curve")
    ex, ey = pts[-1]
    d.line([(ex, ey), (ex - 24, ey - 16)], fill=DARK + (255,), width=5)
    d.line([(ex, ey), (ex - 24, ey + 14)], fill=DARK + (255,), width=5)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if down:
        im = im.rotate(-50, expand=True, resample=Image.BICUBIC)
    return save(im, name)


def pill(text, pt, name):
    t = Image.open(render_text(text, pt, MAG, upper=True, name=name + "_t.png"))
    pw, ph = t.width + 120, t.height + 40
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([4, 4, pw - 5, ph - 5], (ph - 8) // 2, outline=MAG + (255,), width=7)
    im.alpha_composite(t, (60, 20))
    return save(im, name)


def heart(name, px=120, col=MAG):
    im = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(200):
        t = i / 199 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((px / 2 + x * px / 38, px / 2 - y * px / 38))
    d.polygon(pts, fill=col + (255,))
    return save(im, name)


def battery_chart(name):
    """Hand-styled line chart in the deck palette."""
    w, h = int(6.2 * DPI), int(3.4 * DPI)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    days = ["ДС", "СС", "СР", "БС", "ЖМ", "СБ", "ЖС"]
    vals = [100, 55, 8, 15, 45, 80, 100]
    x0, x1, y0, y1 = 70, w - 50, 70, h - 110
    d.rectangle([x0, y0, x0 + (x1 - x0) * 0.43, y1], fill=(248, 220, 228, 255))
    pts = [(x0 + i * (x1 - x0) / 6, y1 - v / 100 * (y1 - y0)) for i, v in enumerate(vals)]
    # smooth
    sm = []
    for i in range(len(pts) - 1):
        for k in range(20):
            t = k / 20
            tt = (1 - math.cos(t * math.pi)) / 2
            sm.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * tt))
    sm.append(pts[-1])
    d.line(sm, fill=MAG + (255,), width=12, joint="curve")
    f = _font(15)
    fs = _font(13)
    for (x, y), v, dd in zip(pts, vals, days):
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(255, 255, 255, 255), outline=DARK + (255,), width=6)
        tl = d.textlength(f"{v}%", font=fs)
        d.text((x - tl / 2, y - 62), f"{v}%", font=fs, fill=DARK + (255,))
        tl = d.textlength(dd, font=f)
        d.text((x - tl / 2, y1 + 22), dd, font=f, fill=DARK + (255,))
    d.line([(x0 - 20, y1), (x1 + 20, y1)], fill=DARK + (255,), width=4)
    im = im.resize((int(w * 0.85), h), Image.LANCZOS)
    return save(im, name)


# ----------------------------------------------------------------- pptx helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
BG = make_bg()


def slide():
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(BG, 0, 0, Inches(SW), Inches(SH))
    return s


def put(s, path, x, y, w=None, h=None, native=False):
    if native:
        im = Image.open(path)
        w = im.width / DPI
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return s.shapes.add_picture(path, Inches(x), Inches(y), **kw)


def T(s, text, x, y, pt=20, color=DARK, maxw=None, align="left", upper=False, lh=1.18, name=None):
    p = render_text(text, pt, color, maxw_in=maxw, align=align, upper=upper, lh=lh, name=name)
    im = Image.open(p)
    w = im.width / DPI
    xx = x if align == "left" else (x - w / 2 if align == "center" else x - w)
    return put(s, p, xx - 0.1 * 0.8, y, w=w)


def H(s, text, x, y, pt=50, maxw=None, align="left", color=MAG):
    return T(s, text, x, y, pt, color, maxw, align, upper=True, lh=1.05)


def HS(s, title, sub, y=0.45):
    p = H(s, title, 0.8, y, 44)
    T(s, sub, 0.8 + p.width / 914400 + 0.15, y + 0.17, 26, DARK, upper=True)


def note(s, text, x, y, arrow=None, ax=0, ay=0, aw=0.9, flip=False, down=False, pt=10):
    T(s, text, x, y, pt, DARK, maxw=2.2, upper=True)
    if arrow:
        put(s, squiggle_arrow(f"arr_{abs(hash((text, ax, ay)))}.png", aw, 0.5, flip, down), ax, ay, w=aw)


# ================================================================= slides
# 1. COVER
s = slide()
put(s, rect_bw("almaty_mountains_0.jpg", 5.4, 3.0, "c_mount.png", web=True, back_off=(0.25, -0.22)), 8.05, 0.15, w=5.25)
put(s, sticker_bw("8.jpg", "hselfie", crop=(0, 120, 720, 1280), model="u2net_human_seg"), 8.6, 1.35, h=6.2)
H(s, "Мен туралы\nпрезентация", 0.75, 0.9, 64, maxw=7.0)
put(s, pill("Бизнес коммуникация сабағы", 18, "pill1.png"), 0.8, 4.35, native=True)
note(s, "бұл мен", 6.0, 3.35, arrow=True, ax=6.95, ay=3.25, aw=1.2)
T(s, "Жарылқады Айша Әсетқызы  ·  Нархоз университеті, 2026", 0.85, 6.6, 13, GREYT)

# 2. 10 FACTS
s = slide()
put(s, rect_bw("almaty_mountains_1.jpg", 4.2, 2.6, "c_mount2.png", web=True, back_off=(-0.2, 0.2)), 8.6, 0.35, w=4.5)
put(s, sticker_bw("7.jpg", "kid7", crop=(60, 150, 680, 1180)), 8.4, 1.25, h=5.9)
H(s, "Ашон туралы\n10 қызықты\nфакт", 0.75, 1.0, 58, maxw=7)
T(s, "*Ашон — менің үйдегі атым", 0.85, 5.2, 14, DARK)
put(s, heart("h1.png", 90), 4.35, 5.18, w=0.3)

# 3. FACT 1
s = slide()
put(s, sticker_bw("8.jpg", "hselfie2", crop=(0, 120, 720, 1280), model="u2net_human_seg", name="hselfie_b.png"), 8.3, 0.75, h=6.6)
H(s, "Факт №1", 0.8, 1.4, 44)
T(s, "Менің есімім — Айша.\n**19 жастамын**", 0.85, 2.35, 26, DARK, maxw=6.5, lh=1.35)
T(s, "*бірақ 5 жасар Ашон әлі ішімде тұр", 0.88, 3.9, 12, DARK)
note(s, "бұл мен", 7.05, 1.0, arrow=True, ax=7.0, ay=1.35, aw=1.15)

# 4. FACT 2
s = slide()
put(s, sticker_bw("5.jpg", "chick", crop=(60, 0, 520, 1280)), 0.55, 1.15, h=5.9)
put(s, rect_bw("6.jpg", 4.3, 2.75, "sib.png", crop=(100, 70, 1110, 760), back_off=(0.2, 0.18), angle=3), 8.25, 3.6, w=4.8)
H(s, "Факт №2", 4.3, 0.85, 44)
T(s, "5 жасар Ашон", 4.35, 1.75, 28, DARK, upper=True)
T(s, "Ол **ағасы мен сіңлісін**\nқатты жақсы көреді", 4.35, 2.55, 20, DARK, maxw=4.6, lh=1.35)
note(s, "балапан кезім", 2.5, 0.55, arrow=True, ax=2.05, ay=0.85, aw=0.8, flip=True)
note(s, "бауырларыммен", 5.9, 6.55, arrow=True, ax=7.25, ay=6.35, aw=0.9)

# 5. FACT 3
s = slide()
put(s, diag_bw("candy_sweets_pile_0.jpg", 6.0, 3.0, "candy_d.png", [(0, 0), (1, 0), (0.75, 0.55), (0.35, 1), (0, 1)],
               web=True), 0.0, 0.0, w=6.0)
put(s, diag_bw("piggy_bank_0.jpg", 5.4, 3.3, "pig_d.png", [(0.35, 0.2), (1, 0), (1, 1), (0, 1)], web=True,
               focus=(0.6, 0.5)), 7.95, 4.2, w=5.4)
H(s, "Факт №3", 5.8, 1.7, 44)
put(s, Image.open(render_text("Бауырлар үшін — бәрі", 22, DARK, upper=True, name="f3s.png")) and render_text(
    "Бауырлар үшін — бәрі", 22, DARK, upper=True, name="f3s.png"), 5.75, 2.55, native=True)
T(s, "Басқа қалаға жарысқа кеткенде Мама «қажетіңді аласың» деп ақша беретін.", 7.05, 0.35, 13, DARK, maxw=5.6, lh=1.3)
T(s, "Ашон **бір тиынын да жаратпай**, қайтарда **тәттіге толтырып** әкеліп, бауырларымен бірге қызықтайтын.",
  0.8, 4.3, 15, DARK, maxw=6.4, lh=1.35)
note(s, "инвестиция: 0 ₸ өзіне", 3.3, 6.35, pt=10)

# 6. FACT 4 — KETTIK
s = slide()
HS(s, "Факт №4", "Кез келген бастамаға — за")
if 0: T(s, "Кез келген бастамаға — за", 3.85, 0.62, 26, DARK, upper=True)
items = [("1.", "Түнгі 12-де кино?", "кеттік!"), ("2.", "Жалғыз демалыс — тауға?", "кеттік!"),
         ("3.", "1 күнге Шымкентке?", "кеттік!")]
for i, (n, q, a) in enumerate(items):
    x = 0.85 + i * 4.15
    T(s, f"__{n}__ {q}", x, 1.55, 15, DARK, maxw=3.9)
    T(s, f"**{a}**", x + 0.2, 2.05, 17, DARK, upper=True)
put(s, sticker_bw("cinema_popcorn_1.jpg", "popcorn", web=True), 0.7, 3.1, h=3.6)
put(s, rect_bw("almaty_mountains_0.jpg", 3.7, 2.4, "m6.png", web=True, back_off=(0.18, 0.18), angle=-2), 4.6, 3.4, w=4.0)
put(s, sticker_bw("shymkent_city_0.jpg", "shym", web=True), 9.35, 2.55, h=4.4)
note(s, "түнгі сеанс", 2.3, 2.9, pt=9)
note(s, "Алматы таулары", 5.4, 6.55, pt=9)
note(s, "Шымкент, 1 күнге", 10.9, 6.85, pt=9)

# 7. FACT 5 — FRIENDS
s = slide()
put(s, rect_bw("9.jpg", 7.0, 4.65, "fr.png", focus=(0.5, 0.45), back_off=(-0.25, 0.25), angle=-2), 5.6, 1.2, w=7.5)
H(s, "Факт №5", 0.8, 1.5, 44)
T(s, "Таныстары\nөте көп", 0.85, 2.4, 28, DARK, upper=True, lh=1.2)
T(s, "Кез келген ортаға **қосылып**,\n**ашыла алады**", 0.85, 3.85, 17, DARK, maxw=4.6, lh=1.35)
note(s, "туған күн, достармен", 2.2, 5.6, arrow=True, ax=4.45, ay=5.45, aw=1.0)

# 8. FACT 6 — MONEY
s = slide()
put(s, sticker_bw("piggy_bank_0.jpg", "piggy", web=True, crop=(500, 0, 1024, 683)), 0.6, 1.0, h=5.6)
H(s, "Факт №6", 6.0, 0.9, 44)
T(s, "Ақша жинағанды\nжақсы көреді", 6.05, 1.8, 26, DARK, upper=True, lh=1.2)
T(s, "**жинау** — сүйікті хоббиі", 7.2, 3.6, 16, DARK)
T(s, "**шығын** — тек бауырларға тәтті", 7.2, 4.3, 16, DARK)
T(s, "**«керек емес»** — ең жиі айтатын сөзі", 7.2, 5.0, 16, DARK)
note(s, "бұл менің банкім", 3.9, 0.7, arrow=True, ax=3.4, ay=1.05, aw=0.9, flip=True)

# 9. FACT 7 — WEAK SIDES
s = slide()
put(s, sticker_bw("cat_portrait_0.jpg", "catgrump", web=True), 8.8, 2.3, h=4.7)
HS(s, "Факт №7", "«Әлсіз» жақтары")
if 0: T(s, "«Әлсіз» жақтары", 3.85, 0.62, 26, DARK, upper=True)
weak = [("1.", "Ренжіткен адам ертесі **күліп қараса** — бар реніш ұмытылады"),
        ("2.", "Ешкімді **аса жақын ұстамайды**, оңай сенбейді"),
        ("3.", "**Жеке жүргенді** жақсы көреді"),
        ("4.", "**Азартты**: жеңбей тынбайды")]
for i, (n, t_) in enumerate(weak):
    T(s, f"__{n}__  {t_}", 0.85, 1.7 + i * 1.12, 17, DARK, maxw=7.4, lh=1.3)
note(s, "мен, ренжігенде (5 минут)", 9.6, 1.45, arrow=True, ax=10.6, ay=1.85, aw=0.8, down=True)

# 10. FACT 8 — SOCIAL BATTERY
s = slide()
put(s, sticker_bw("laptop_on_bed_1.jpg", "laptop", web=True), 8.75, 3.25, h=3.9)
HS(s, "Факт №8", "Соц батарея")
if 0: T(s, "Соц батарея", 3.85, 0.62, 26, DARK, upper=True)
put(s, battery_chart("bat.png"), 0.6, 1.5, w=6.6)
T(s, "**3 күн сабақ** → **3 күн үйде** қалпына келу", 0.85, 6.2, 16, DARK)
T(s, "Кей күндері сериалды **таңға дейін** қарап, күнін кино мен сериалмен өткізеді", 8.6, 1.4, 14, DARK,
  maxw=4.3, lh=1.3)
note(s, "05:00. «тағы бір серия...»", 8.3, 6.85, pt=10)

# 11. FACT 9 — PETS
s = slide()
HS(s, "Факт №9", "Үй жануарлары дилеммасы")
if 0: T(s, "Үй жануарлары дилеммасы", 3.85, 0.62, 26, DARK, upper=True)
T(s, "Үйде не асырасақ та — ит, мысық, попугай, тауық, тасбақа — **өліп қала береді**. Сол үшін **бауыр басқысы келмейді**.",
  0.85, 1.45, 15, DARK, maxw=7.0, lh=1.3)
row = [("parrot_bird_0.jpg", "parrot", "попугай", None), ("rooster_hen_farm_2.jpg", "hen2", "тауық", (230, 0, 1024, 600)),
       ("turtle_tortoise_1.jpg", "turtle2", "тасбақа", None)]
for i, (f_, k, lab, cr) in enumerate(row):
    put(s, sticker_bw(f_, k, web=True, crop=cr), 0.75 + i * 2.45, 3.0, h=2.5 if k != "turtle2" else 1.7)
    T(s, lab, 1.65 + i * 2.45, 5.75, 12, GREYT, upper=True, align="center")
put(s, sticker_bw("saluki_dog_0.jpg", "saluki", web=True, crop=(0, 60, 820, 683)), 8.1, 1.7, h=4.0)
put(s, sticker_bw("cat_portrait_1.jpg", "cat2", web=True), 10.6, 3.6, h=3.4)
note(s, "бірақ жүрегімде: мысықтар мен тазылар", 8.2, 6.6, pt=10)
put(s, heart("h2.png", 90), 12.55, 3.4, w=0.4)

# 12. FACT 10 — HOBBIES
s = slide()
HS(s, "Факт №10", "Қызыққан істері")
if 0: T(s, "Қызыққан істері", 4.15, 0.62, 26, DARK, upper=True)
put(s, sticker_bw("podcast_microphone_1.jpg", "mic", web=True), 0.55, 1.55, h=2.6)
T(s, "**Подкаст** — әр адамның пікірі мен көзқарасы қызық, бәрін білгісі келеді", 0.75, 4.35, 12.5, DARK, maxw=3.0,
  lh=1.3)
put(s, rect_bw("yoga_pose_woman_0.jpg", 2.8, 1.9, "yoga.png", web=True, back_off=(0.15, 0.15)), 3.85, 1.6, w=3.05)
T(s, "**Йога** — 13 жасынан бері", 4.0, 3.85, 12.5, DARK)
put(s, rect_bw("gouache_paint_brushe_0.jpg", 2.8, 1.9, "gou.png", web=True, back_off=(-0.15, 0.15)), 7.0, 1.6, w=3.05)
T(s, "**Гуашь** — сурет салу", 7.2, 3.85, 12.5, DARK)
put(s, rect_bw("smartphone_filming_1.jpg", 2.6, 3.4, "film.png", web=True, back_off=(0.15, -0.15)), 10.25, 1.2,
    w=2.85)
T(s, "**Монтаж** — LG телефонымен, 2017 жылдан", 10.35, 4.95, 12.5, DARK, maxw=2.6, lh=1.3)
T(s, "**YouTube** түсірген, **фудблогерлікпен** айналысқан", 4.0, 4.55, 15, DARK, maxw=5.8, lh=1.3)
T(s, "__2017__  монтаж   ·   __2020__  йога   ·   __2026__  Нархоз", 4.0, 5.6, 14, DARK)
note(s, "мен камера алдында да, артында да", 0.75, 6.6, pt=10)

# 13. DREAM
s = slide()
put(s, sticker_bw("7.jpg", "kid7b", crop=(60, 150, 680, 1180), name="kid_end.png"), 0.6, 1.3, h=5.6)
put(s, sticker_bw("8.jpg", "hselfie3", crop=(0, 120, 720, 1280), model="u2net_human_seg", name="hselfie_end.png"), 9.15, 0.9, h=6.2)
H(s, "Арман", 6.67, 1.15, 50, align="center")
T(s, "Оның **үлкен арманы** бар, және оның\nорындалуына сенімдімін, Ашон", 6.67, 2.3, 19, DARK, align="center",
  lh=1.4)
put(s, heart("h3.png", 120), 6.45, 3.45, w=0.45)
put(s, squiggle_arrow("arr_end.png", 2.2, 0.7), 5.55, 4.25, w=2.2)
H(s, "Рақмет!", 6.67, 5.3, 54, align="center")
note(s, "Ашон", 1.2, 0.9, pt=11)
note(s, "Айша", 11.7, 0.55, pt=11)

prs.save(OUT)
print("saved", OUT, len(prs.slides))
